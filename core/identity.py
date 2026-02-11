"""Pillar 1: Identity - Persistent Trading Agent Personas

@desc: On-chain identity management for autonomous trading agents
@version: 1.0.0
"""
import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from enum import Enum


class AgentState(Enum):
    CREATED = "created"
    ACTIVE = "active"
    PAUSED = "paused"
    MIGRATING = "migrating"
    TERMINATED = "terminated"


@dataclass
class TradingHistory:
    """Immutable trading record"""
    timestamp: float
    pair: str
    action: str  # BUY, SELL, HOLD
    entry_price: float
    exit_price: Optional[float]
    pnl: float
    confidence: float
    regime: str
    signature: str = ""
    
    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "pair": self.pair,
            "action": self.action,
            "entry_price": self.entry_price,
            "exit_price": self.exit_price,
            "pnl": self.pnl,
            "confidence": self.confidence,
            "regime": self.regime,
            "signature": self.signature
        }


@dataclass
class ReputationScore:
    """Multi-dimensional reputation system"""
    overall: float = 0.0
    accuracy: float = 0.0
    consistency: float = 0.0
    risk_management: float = 0.0
    total_trades: int = 0
    profitable_trades: int = 0
    total_pnl: float = 0.0
    sharpe_ratio: float = 0.0
    max_drawdown: float = 0.0
    
    def update(self, trade_result: TradingHistory):
        """Update reputation based on trade outcome"""
        self.total_trades += 1
        if trade_result.pnl > 0:
            self.profitable_trades += 1
        self.total_pnl += trade_result.pnl
        
        # Update accuracy
        self.accuracy = self.profitable_trades / self.total_trades if self.total_trades > 0 else 0
        
        # Update overall score (weighted)
        self.overall = (
            self.accuracy * 0.4 +
            min(1.0, max(0.0, 0.5 + self.total_pnl / 10000)) * 0.3 +
            self.consistency * 0.3
        )


class AutonomousEngramAgent:
    """ENGRAM trading agent with on-chain identity"""
    
    def __init__(self, wallet_address: str, private_key: str = None):
        # Set timestamps FIRST
        self.created_at = time.time()
        
        # Virtuals Protocol identity foundation
        self.wallet_address = wallet_address
        self.private_key = private_key or self._generate_key()
        
        # Compute agent_id (depends on created_at)
        self.agent_id = self._compute_agent_id()
        
        # State management
        self.state = AgentState.CREATED
        
        # Reputation and history - MUST be before state_hash
        self.reputation = ReputationScore()
        self.trading_history: List[TradingHistory] = []
        
        # NOW we can compute state_hash (depends on reputation)
        self.state_hash = self._compute_state_hash()
        
        # ENGRAM semantic core integration
        self.engram_config = {
            "pattern_memory_size": 1000,
            "regime_sensitivity": 0.7,
            "confidence_threshold": 0.75
        }
        
        # On-chain registration
        self.registration_tx: Optional[str] = None
        self.block_number: Optional[int] = None
    
    def _generate_key(self) -> str:
        """Generate deterministic key from wallet"""
        return hashlib.sha256(f"engram_agent_{self.wallet_address}_{self.created_at}".encode()).hexdigest()
    
    def _compute_agent_id(self) -> str:
        """Compute unique agent identifier"""
        return hashlib.sha256(f"{self.wallet_address}:{self.created_at}".encode()).hexdigest()[:16]
    
    def _compute_state_hash(self) -> str:
        """Compute current state hash for on-chain verification"""
        state_data = {
            "wallet": self.wallet_address,
            "reputation": self.reputation.overall,
            "trades": len(self.trading_history),
            "state": self.state.value,
            "timestamp": time.time()
        }
        return hashlib.sha256(json.dumps(state_data, sort_keys=True).encode()).hexdigest()
    
    def sign_decision(self, decision: dict) -> str:
        """Cryptographically sign a trading decision"""
        decision_str = json.dumps(decision, sort_keys=True)
        signature = hashlib.sha256(f"{decision_str}:{self.private_key}".encode()).hexdigest()
        return signature
    
    def verify_signature(self, decision: dict, signature: str) -> bool:
        """Verify a signed decision"""
        expected = self.sign_decision(decision)
        return expected == signature
    
    def record_trade(self, trade: TradingHistory) -> str:
        """Record trade with cryptographic proof"""
        # Sign the trade
        trade.signature = self.sign_decision(trade.to_dict())
        
        # Add to history
        self.trading_history.append(trade)
        
        # Update reputation
        self.reputation.update(trade)
        
        # Update state hash
        old_hash = self.state_hash
        self.state_hash = self._compute_state_hash()
        
        # Return state evolution proof
        return hashlib.sha256(f"{old_hash}:{self.state_hash}:{trade.signature}".encode()).hexdigest()
    
    def get_identity_proof(self) -> dict:
        """Get verifiable identity proof"""
        return {
            "agent_id": self.agent_id,
            "wallet_address": self.wallet_address,
            "state_hash": self.state_hash,
            "reputation_score": self.reputation.overall,
            "total_trades": len(self.trading_history),
            "created_at": self.created_at,
            "state": self.state.value
        }
    
    def migrate_state(self, new_wallet: str) -> bool:
        """Migrate agent to new wallet while preserving identity"""
        if self.state == AgentState.ACTIVE:
            self.state = AgentState.MIGRATING
            old_wallet = self.wallet_address
            self.wallet_address = new_wallet
            self.state_hash = self._compute_state_hash()
            self.state = AgentState.ACTIVE
            return True
        return False
    
    def to_json(self) -> dict:
        """Serialize agent state"""
        return {
            "agent_id": self.agent_id,
            "wallet_address": self.wallet_address,
            "state": self.state.value,
            "created_at": self.created_at,
            "reputation": {
                "overall": self.reputation.overall,
                "accuracy": self.reputation.accuracy,
                "total_trades": self.reputation.total_trades,
                "profitable_trades": self.reputation.profitable_trades,
                "total_pnl": self.reputation.total_pnl
            },
            "state_hash": self.state_hash,
            "config": self.engram_config
        }
