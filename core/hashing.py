import logging
from typing import Dict, List
import numpy as np
from sympy import isprime
from .config import EngramConfig
from .tokenizer import CompressedTokenizer

logger = logging.getLogger(__name__)


def find_next_prime(start: int, seen_primes: set) -> int:
    """Find next prime not in seen_primes starting from start."""
    candidate = start + 1
    while True:
        if isprime(candidate) and candidate not in seen_primes:
            return candidate
        candidate += 1


class NgramHashMapping:
    """
    Deterministic N-gram hashing with prime-based modulo.
    
    For each layer, generates unique hash for each n-gram (2..max_ngram_size)
    across multiple heads. Uses prime numbers to minimize collisions.
    
    Based on: deepseek-ai/Engram engram_demo_v1.py
    """
    
    def __init__(
        self,
        config: EngramConfig,
        tokenizer: CompressedTokenizer,
    ):
        self.config = config
        self.tokenizer = tokenizer
        self.tokenizer_vocab_size = len(tokenizer)
        
        if self.config.pad_id is not None:
            self.pad_id = int(tokenizer.lookup_table[self.config.pad_id])
        else:
            self.pad_id = 0
        
        # Generate layer-specific multipliers
        self.layer_multipliers = self._generate_layer_multipliers()
        
        # Calculate per-layer vocab sizes (prime numbers)
        self.vocab_size_across_layers = self._calculate_vocab_sizes()
        
        logger.info(f"NgramHashMapping initialized: {len(self.config.layer_ids)} layers, "
                   f"max_ngram={self.config.max_ngram_size}, heads={self.config.n_head_per_ngram}")
    
    def _generate_layer_multipliers(self) -> Dict[int, np.ndarray]:
        """Generate unique multipliers per layer for deterministic hashing."""
        layer_multipliers = {}
        max_long = np.iinfo(np.int64).max
        M_max = int(max_long // self.tokenizer_vocab_size)
        half_bound = max(1, M_max // 2)
        PRIME_1 = 10007
        
        for layer_id in self.config.layer_ids:
            base_seed = int(self.config.seed + PRIME_1 * int(layer_id))
            rng = np.random.default_rng(base_seed)
            r = rng.integers(
                low=0,
                high=half_bound,
                size=(self.config.max_ngram_size,),
                dtype=np.int64
            )
            multipliers = r * 2 + 1  # Ensure odd numbers for better mixing
            layer_multipliers[layer_id] = multipliers
            
        return layer_multipliers
    
    def _calculate_vocab_sizes(self) -> Dict[int, List[List[int]]]:
        """Calculate prime-numbered vocab sizes per n-gram and head."""
        vocab_size_across_layers = {}
        
        for layer_id in self.config.layer_ids:
            all_ngram_vocab_sizes = []
            seen_primes = set()
            
            for ngram in range(2, self.config.max_ngram_size + 1):
                n_gram_index = ngram - 2
                vocab_size = self.config.engram_vocab_size[n_gram_index]
                num_head = self.config.n_head_per_ngram
                
                current_ngram_heads_sizes = []
                current_prime_search_start = vocab_size - 1
                
                for _ in range(num_head):
                    found_prime = find_next_prime(
                        current_prime_search_start, 
                        seen_primes
                    )
                    seen_primes.add(found_prime)
                    current_ngram_heads_sizes.append(found_prime)
                    current_prime_search_start = found_prime
                
                all_ngram_vocab_sizes.append(current_ngram_heads_sizes)
            
            vocab_size_across_layers[layer_id] = all_ngram_vocab_sizes
            
        return vocab_size_across_layers
    
    def _get_ngram_hashes(
        self,
        input_ids: np.ndarray,
        layer_id: int,
    ) -> np.ndarray:
        """
        Compute deterministic hashes for all n-grams (2..max_ngram_size).
        
        Args:
            input_ids: [batch, seq_len] token IDs (already compressed)
            layer_id: which layer's multipliers to use
            
        Returns:
            hash_ids: [batch, seq_len, total_heads] where total_heads = 
                      sum_{n=2}^{max_ngram} (n_head_per_ngram)
        """
        x = np.asarray(input_ids, dtype=np.int64)
        B, T = x.shape
        
        multipliers = self.layer_multipliers[layer_id]
        
        # Create shifted versions for n-gram extraction
        def shift_k(k: int) -> np.ndarray:
            if k == 0:
                return x
            shifted = np.pad(x, ((0, 0), (k, 0)), 
                           mode='constant', constant_values=self.pad_id)[:, :T]
            return shifted
        
        base_shifts = [shift_k(k) for k in range(self.config.max_ngram_size)]
        
        all_hashes = []
        
        # Process each n-gram size
        for n in range(2, self.config.max_ngram_size + 1):
            n_gram_index = n - 2
            tokens = base_shifts[:n]
            
            # Mix tokens using multipliers with XOR
            mix = (tokens[0] * multipliers[0])
            for k in range(1, n):
                mix = np.bitwise_xor(mix, tokens[k] * multipliers[k])
            
            # Apply modulo per head with different prime bases
            num_heads_for_this_ngram = self.config.n_head_per_ngram
            head_vocab_sizes = self.vocab_size_across_layers[layer_id][n_gram_index]
            
            for j in range(num_heads_for_this_ngram):
                mod = int(head_vocab_sizes[j])
                head_hash = mix % mod
                all_hashes.append(head_hash.astype(np.int64, copy=False))
        
        # Stack to [B, T, total_heads]
        return np.stack(all_hashes, axis=2)
    
    def hash(self, input_ids: np.ndarray) -> Dict[int, np.ndarray]:
        """
        Compute hashes for all configured layers.
        
        Args:
            input_ids: [batch, seq_len] raw token IDs
            
        Returns:
            Dict mapping layer_id -> hash tensor [batch, seq_len, total_heads]
        """
        # First compress tokens
        compressed_ids = self.tokenizer(input_ids)
        
        # Compute hashes for each layer
        hash_ids_for_all_layers = {}
        for layer_id in self.config.layer_ids:
            hash_ids_for_all_layers[layer_id] = self._get_ngram_hashes(
                compressed_ids, layer_id=layer_id
            )
        
        return hash_ids_for_all_layers
