from dataclasses import dataclass, field
from typing import List

@dataclass
class EngramConfig:
    tokenizer_name: str = "deepseek-ai/DeepSeek-V3"
    max_ngram_size: int = 4
    n_embed_per_ngram: int = 512
    n_head_per_ngram: int = 8
    layer_ids: List[int] = field(default_factory=lambda: [1, 15])
    engram_vocab_size: List[int] = field(default_factory=lambda: [129280*5, 129280*5, 129280*5])
    kernel_size: int = 4
    hc_mult: int = 4
    pad_id: int = 2
    seed: int = 42

@dataclass
class BackboneConfig:
    hidden_size: int = 1024
    hc_mult: int = 4
    vocab_size: int = 129280
    num_layers: int = 30

@dataclass
class TrainingConfig:
    total_params: int = 27_000_000_000  # 27B
    batch_size: int = 32
    learning_rate: float = 1e-4
    gradient_accumulation_steps: int = 4
    max_seq_len: int = 8192
    use_deepspeed: bool = True
    engram_ratio: float = 0.25  # Default from U-shaped law
