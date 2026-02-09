import logging
from typing import Dict, List
import numpy as np
from transformers import AutoTokenizer
from tokenizers import normalizers, Regex

logger = logging.getLogger(__name__)

SENTINEL = "\uE000"

class CompressedTokenizer:
    """
    Tokenizer that compresses vocabulary by normalizing text and mapping
    multiple tokens to the same normalized form. Reduces memory footprint
    for Engram's embedding tables.
    
    Based on: deepseek-ai/Engram engram_demo_v1.py
    """
    
    def __init__(self, tokenizer_name_or_path: str):
        self.tokenizer = AutoTokenizer.from_pretrained(
            tokenizer_name_or_path, 
            trust_remote_code=True
        )
        self.normalizer = normalizers.Sequence([
            normalizers.NFKC(),
            normalizers.NFD(),
            normalizers.StripAccents(),
            normalizers.Lowercase(),
            normalizers.Replace(Regex(r"[ \t\r\n]+"), " "),
            normalizers.Replace(Regex(r"^ $"), SENTINEL),
            normalizers.Strip(),
            normalizers.Replace(SENTINEL, " "),
        ])
        self.lookup_table, self.num_new_token = self._build_lookup_table()
        logger.info(f"CompressedTokenizer initialized: {self.num_new_token} unique normalized tokens")
    
    def __len__(self) -> int:
        return self.num_new_token
    
    def _build_lookup_table(self) -> tuple:
        """Build mapping from original token IDs to compressed normalized token IDs."""
        old2new: Dict[int, int] = {}
        key2new: Dict[str, int] = {}
        new_tokens: List[str] = []
        
        vocab_size = len(self.tokenizer)
        logger.debug(f"Building lookup table for vocab size {vocab_size}")
        
        for tid in range(vocab_size):
            text = self.tokenizer.decode([tid], skip_special_tokens=False)
            
            if "" in text:
                # Use raw token string for unknown characters
                key = self.tokenizer.convert_ids_to_tokens(tid)
            else:
                norm = self.normalizer.normalize_str(text)
                key = norm if norm else text

            nid = key2new.get(key)
            if nid is None:
                nid = len(new_tokens)
                key2new[key] = nid
                new_tokens.append(key)
            old2new[tid] = nid
        
        # Create numpy array for fast lookup
        lookup = np.empty(vocab_size, dtype=np.int64)
        for tid in range(vocab_size):
            lookup[tid] = old2new[tid]
        
        logger.info(f"Lookup table built: {len(new_tokens)} unique normalized tokens")
        return lookup, len(new_tokens)
    
    def __call__(self, input_ids: np.ndarray) -> np.ndarray:
        """
        Compress input IDs using the lookup table.
        
        Args:
            input_ids: numpy array of token IDs [batch, seq_len]
            
        Returns:
            Compressed token IDs [batch, seq_len]
        """
        if input_ids.size == 0:
            raise ValueError("input_ids cannot be empty")
        
        arr = np.asarray(input_ids, dtype=np.int64)
        pos_mask = arr >= 0
        out = arr.copy()
        valid_ids = arr[pos_mask]
        out[pos_mask] = self.lookup_table[valid_ids]
        return out

    def decode(self, compressed_ids: np.ndarray) -> List[str]:
        """Decode compressed IDs back to text (approximate)."""
        # In production, we'd maintain reverse mapping; for now approximate
        return [self.tokenizer.decode([int(pid)]) for pid in compressed_ids.flatten()]
