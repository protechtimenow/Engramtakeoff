import logging
from typing import List
import torch
import torch.nn as nn

logger = logging.getLogger(__name__)


class MultiHeadEmbedding(nn.Module):
    """
    Multi-head embedding table that supports O(1) lookup for multiple
    n-gram heads using a single large embedding matrix with offsets.
    
    Each head has its own vocabulary size N_i. We concatenate all heads
    and use an offsets trick: embedding[id + offset] gives the correct
    vector for that head.
    
    Based on: deepseek-ai/Engram engram_demo_v1.py
    """
    
    def __init__(self, list_of_N: List[int], D: int):
        """
        Args:
            list_of_N: List of vocabulary sizes for each head
            D: Embedding dimension per head (total output will be sum(N_i) * D? Actually we concatenate)
        """
        super().__init__()
        self.num_heads = len(list_of_N)
        self.embedding_dim = D
        
        # Compute offsets for each head's range in the unified embedding table
        offsets = [0]
        for n in list_of_N[:-1]:
            offsets.append(offsets[-1] + n)
        
        self.register_buffer("offsets", torch.tensor(offsets, dtype=torch.long))
        
        total_N = sum(list_of_N)
        self.embedding = nn.Embedding(num_embeddings=total_N, embedding_dim=D)
        
        logger.info(f"MultiHeadEmbedding: {self.num_heads} heads, total vocab={total_N}, dim={D}")
    
    def forward(self, input_ids: torch.Tensor) -> torch.Tensor:
        """
        Lookup embeddings for multiple heads.
        
        Args:
            input_ids: LongTensor of shape [batch, seq_len, num_heads]
                Each value should be in [0, N_i) for its head dimension
                
        Returns:
            embeddings: Tensor of shape [batch, seq_len, num_heads * D]
                Concatenated embeddings for all heads
        """
        if input_ids.dim() != 3:
            raise ValueError(f"Expected input_ids shape [B, L, H], got {input_ids.shape}")
        
        B, L, H = input_ids.shape
        if H != self.num_heads:
            raise ValueError(f"Input has {H} heads but expected {self.num_heads}")
        
        # Add offsets to each head dimension to get global embedding indices
        # offsets: [H] -> [1,1,H] for broadcasting
        offsets = self.offsets.view(1, 1, -1)
        global_ids = input_ids + offsets
        
        # Lookup: [B, L, H, D]
        embedded = self.embedding(global_ids)
        
        # Flatten heads into feature dimension: [B, L, H*D]
        output = embedded.flatten(start_dim=2)
        
        return output


def test_multi_head_embedding():
    """Simple sanity test."""
    import torch
    # 3 heads with vocab sizes [10, 20, 15], embedding dim=8
    mhe = MultiHeadEmbedding([10, 20, 15], D=8)
    batch, seq_len, heads = 2, 5, 3
    # Random head-specific IDs
    x = torch.stack([
        torch.randint(0, 10, (batch, seq_len)),
        torch.randint(0, 20, (batch, seq_len)),
        torch.randint(0, 15, (batch, seq_len)),
    ], dim=-1)
    out = mhe(x)
    assert out.shape == (batch, seq_len, 3*8)
    print(f"✅ MultiHeadEmbedding test passed: {out.shape}")


if __name__ == "__main__":
    test_multi_head_embedding()
