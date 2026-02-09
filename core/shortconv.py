import logging
import torch
import torch.nn as nn

logger = logging.getLogger(__name__)


class RMSNorm(nn.Module):
    """Root Mean Square Layer Normalization."""
    def __init__(self, hidden_size: int, eps: float = 1e-5):
        super().__init__()
        self.weight = nn.Parameter(torch.ones(hidden_size))
        self.eps = eps
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: [B, L, D]
        rms = torch.sqrt(x.pow(2).mean(-1, keepdim=True) + self.eps)
        return self.weight * (x / rms)


class ShortConv(nn.Module):
    """
    Short-range convolutional mixer for local pattern capture.
    
    Uses depthwise 1D convolution with per-head RMSNorm and SiLU activation.
    Processes each head independently then recombines.
    
    Based on: deepseek-ai/Engram engram_demo_v1.py
    """
    
    def __init__(
        self,
        hidden_size: int,
        kernel_size: int = 4,
        dilation: int = 1,
        norm_eps: float = 1e-5,
        hc_mult: int = 4,
        activation: bool = True,
    ):
        super().__init__()
        self.hc_mult = hc_mult
        self.activation = activation
        self.hidden_size = hidden_size
        
        total_channels = hidden_size * hc_mult
        
        # Depthwise 1D convolution
        self.conv = nn.Conv1d(
            in_channels=total_channels,
            out_channels=total_channels,
            kernel_size=kernel_size,
            groups=total_channels,  # depthwise
            bias=False,
            padding=(kernel_size - 1) * dilation,
            dilation=dilation,
        )
        
        # Per-head RMSNorm
        self.norms = nn.ModuleList([
            RMSNorm(hidden_size, eps=norm_eps) 
            for _ in range(hc_mult)
        ])
        
        if self.activation:
            self.act_fn = nn.SiLU()
        
        logger.info(f"ShortConv: hc_mult={hc_mult}, kernel={kernel_size}, dilation={dilation}")
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: [B, L, G, D] where G=hc_mult, D=hidden_size
        Returns:
            y: [B, L, G, D]
        """
        B, T, G, C = x.shape
        
        if G != self.hc_mult:
            raise ValueError(f"Input groups {G} != hc_mult {self.hc_mult}")
        if C != self.hidden_size:
            raise ValueError(f"Input dim {C} != hidden_size {self.hidden_size}")
        
        # Apply RMSNorm per head, then concatenate for conv
        normed_chunks = []
        for i in range(G):
            chunk = x[:, :, i, :]  # [B, T, D]
            normed_chunks.append(self.norms[i](chunk))
        
        x_norm = torch.cat(normed_chunks, dim=-1)  # [B, T, G*D]
        
        # Conv expects [B, C, T]
        x_bct = x_norm.transpose(1, 2)  # [B, G*D, T]
        y_bct = self.conv(x_bct)
        # Crop to original length (conv may pad)
        y_bct = y_bct[..., :T]
        
        if self.activation:
            y_bct = self.act_fn(y_bct)
        
        # Reshape back to [B, L, G, D]
        y = y_bct.transpose(1, 2).view(B, T, G, C).contiguous()
        
        return y


def test_shortconv():
    """Sanity test for ShortConv."""
    batch, seq_len, hc_mult, hidden = 2, 10, 4, 16
    x = torch.randn(batch, seq_len, hc_mult, hidden)
    conv = ShortConv(hidden_size=hidden, hc_mult=hc_mult, kernel_size=4)
    y = conv(x)
    assert y.shape == x.shape
    print(f"✅ ShortConv test passed: {y.shape}")


if __name__ == "__main__":
    test_shortconv()
