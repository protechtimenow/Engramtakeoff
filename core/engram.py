import logging
import math
from typing import Dict
import torch
import torch.nn as nn
from .config import EngramConfig, BackboneConfig
from .tokenizer import CompressedTokenizer
from .hashing import NgramHashMapping
from .embedding import MultiHeadEmbedding
from .shortconv import ShortConv

logger = logging.getLogger(__name__)


class Engram(nn.Module):
    """
    Engram: Conditional Memory via Scalable Lookup.
    
    Augments transformer backbone with O(1) knowledge retrieval using
    deterministic N-gram hashing and multi-head embedding tables.
    
    Based on: deepseek-ai/Engram engram_demo_v1.py
    
    Input shapes:
        hidden_states: [B, L, G, D] where G=hc_mult, D=hidden_size
        input_ids: [B, L]
    Output shape:
        [B, L, D] (ready for residual addition)
    """
    
    def __init__(self, config: EngramConfig, backbone_config: BackboneConfig, layer_id: int):
        super().__init__()
        self.config = config
        self.backbone_config = backbone_config
        self.layer_id = layer_id
        
        if layer_id not in config.layer_ids:
            raise ValueError(f"Layer {layer_id} not in configured Engram layers {config.layer_ids}")
        
        # Initialize tokenizer
        self.tokenizer = CompressedTokenizer(config.tokenizer_name)
        
        # Initialize deterministic hashing
        self.hash_mapping = NgramHashMapping(config, self.tokenizer)
        
        # Get total number of heads from hash mapping for this layer
        # The hash mapping returns [B, L, total_heads] where total_heads = 
        # sum_{n=2}^{max_ngram} (n_head_per_ngram)
        total_heads = (config.max_ngram_size - 1) * config.n_head_per_ngram
        
        # Multi-head embedding: each head gets its own vocab slice
        # We need list of vocab sizes for each head
        head_vocab_sizes = []
        for ngram_idx in range(config.max_ngram_size - 1):
            # For each n-gram size, we have n_head_per_ngram heads
            head_vocab_sizes.extend(
                self.hash_mapping.vocab_size_across_layers[layer_id][ngram_idx]
            )
        
        # Embedding dimension per head
        embed_dim_per_head = config.n_embed_per_ngram // config.n_head_per_ngram
        
        self.multi_head_embedding = MultiHeadEmbedding(
            list_of_N=head_vocab_sizes,
            D=embed_dim_per_head,
        )
        
        # ShortConv for local pattern capture
        self.short_conv = ShortConv(
            hidden_size=backbone_config.hidden_size,
            kernel_size=config.kernel_size,
            dilation=config.max_ngram_size,  # Dilation matches max n-gram for receptive field
            hc_mult=backbone_config.hc_mult,
        )
        
        # Projection layers
        engram_hidden_size = (config.max_ngram_size - 1) * config.n_embed_per_ngram
        self.value_proj = nn.Linear(engram_hidden_size, backbone_config.hidden_size)
        
        # Key projections per head channel (hc_mult)
        self.key_projs = nn.ModuleList([
            nn.Linear(engram_hidden_size, backbone_config.hidden_size)
            for _ in range(backbone_config.hc_mult)
        ])
        
        # RMSNorm per head channel
        self.norm1 = nn.ModuleList([
            nn.RMSNorm(backbone_config.hidden_size, eps=1e-5)
            for _ in range(backbone_config.hc_mult)
        ])
        self.norm2 = nn.ModuleList([
            nn.RMSNorm(backbone_config.hidden_size, eps=1e-5)
            for _ in range(backbone_config.hc_mult)
        ])
        
        logger.info(f"Engram layer {layer_id} initialized: "
                   f"total_heads={total_heads}, embed_dim_per_head={embed_dim_per_head}, "
                   f"engram_hidden={engram_hidden_size}")
    
    def forward(self, hidden_states: torch.Tensor, input_ids: torch.Tensor) -> torch.Tensor:
        """
        Args:
            hidden_states: [B, L, G, D] from backbone (G=hc_mult, D=hidden_size)
            input_ids: [B, L] token IDs
            
        Returns:
            output: [B, L, D] to be added to residual
        """
        # Validate inputs
        if hidden_states.dim() != 4:
            raise ValueError(f"Expected hidden_states [B,L,G,D], got {hidden_states.shape}")
        if input_ids.dim() != 2:
            raise ValueError(f"Expected input_ids [B,L], got {input_ids.shape}")
        
        B, L, G, D = hidden_states.shape
        if G != self.backbone_config.hc_mult:
            raise ValueError(f"hidden_states G={G} != backbone hc_mult={self.backbone_config.hc_mult}")
        if D != self.backbone_config.hidden_size:
            raise ValueError(f"hidden_states D={D} != backbone hidden_size={self.backbone_config.hidden_size}")
        
        # Convert input_ids to numpy for hashing (batch processing)
        input_ids_np = input_ids.detach().cpu().numpy()
        
        # Compute deterministic hashes for this layer
        hash_ids_np = self.hash_mapping.hash(input_ids_np)[self.layer_id]  # [B, L, total_heads]
        hash_ids = torch.from_numpy(hash_ids_np).to(hidden_states.device)  # [B, L, total_heads]
        
        # Lookup embeddings: [B, L, total_heads, embed_dim_per_head] -> flatten to [B, L, engram_hidden]
        embeddings = self.multi_head_embedding(hash_ids)  # [B, L, (total_heads * embed_dim_per_head)]
        
        # Compute gating for each head channel
        gates = []
        for hc_idx in range(self.backbone_config.hc_mult):
            # Project embeddings to key space
            key = self.key_projs[hc_idx](embeddings)  # [B, L, hidden_size]
            normed_key = self.norm1[hc_idx](key)
            
            # Get query from this head channel
            query = hidden_states[:, :, hc_idx, :]  # [B, L, hidden_size]
            normed_query = self.norm2[hc_idx](query)
            
            # Dot product attention-like gating
            gate = (normed_key * normed_query).sum(dim=-1) / math.sqrt(self.backbone_config.hidden_size)
            # Apply sqrt(abs) * sign for gradient stability
            gate = gate.abs().clamp_min(1e-6).sqrt() * gate.sign()
            gate = gate.sigmoid().unsqueeze(-1)  # [B, L, 1]
            gates.append(gate)
        
        gates = torch.stack(gates, dim=2)  # [B, L, G, 1]
        
        # Apply gated value projection
        value = self.value_proj(embeddings)  # [B, L, hidden_size]
        value = value.unsqueeze(2).expand(-1, -1, G, -1)  # [B, L, G, hidden_size]
        gated_value = gates * value  # [B, L, G, hidden_size]
        
        # ShortConv residual within Engram
        conv_out = self.short_conv(gated_value)  # [B, L, G, hidden_size]
        output = gated_value + conv_out  # [B, L, G, hidden_size]
        
        # Sum over head channels to get final [B, L, hidden_size]
        output = output.sum(dim=2)  # [B, L, hidden_size]
        
        return output


def test_engram():
    """Sanity test for full Engram module."""
    from .config import BackboneConfig
    
    backbone_cfg = BackboneConfig(hidden_size=64, hc_mult=4, vocab_size=1000, num_layers=30)
    engram_cfg = EngramConfig(
        tokenizer_name="deepseek-ai/DeepSeek-V3",
        max_ngram_size=4,
        n_embed_per_ngram=32,
        n_head_per_ngram=2,
        layer_ids=[1],
        engram_vocab_size=[1000, 1000, 1000],
        kernel_size=4,
        hc_mult=4,
    )
    
    engram = Engram(engram_cfg, backbone_cfg, layer_id=1)
    
    batch, seq_len = 2, 16
    hidden_states = torch.randn(batch, seq_len, backbone_cfg.hc_mult, backbone_cfg.hidden_size)
    input_ids = torch.randint(0, backbone_cfg.vocab_size, (batch, seq_len))
    
    output = engram(hidden_states, input_ids)
    assert output.shape == (batch, seq_len, backbone_cfg.hidden_size)
    print(f"✅ Engram test passed: {output.shape}")


if __name__ == "__main__":
    test_engram()
