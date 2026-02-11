"""Pillar 4: Social - Agent Trading Networks

@desc: Social coordination layer for trading agents
@version: 1.0.0
"""
import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List, Set
from enum import Enum


class MessageType(Enum):
    INTELLIGENCE = "intelligence"
    SIGNAL_SHARE = "signal_share"
    CLUSTER_INVITE = "cluster_invite"
    REPUTATION_UPDATE = "reputation_update"
    COORDINATION = "coordination"


class ClusterRole(Enum):
    ANALYZER = "analyzer"
    RISK_MANAGER = "risk_manager"
    EXECUTOR = "executor"
    MONITOR = "monitor"
    COORDINATOR = "coordinator"


@dataclass
class AgentMessage:
    """Message between agents"""
    sender_wallet: str
    message_type: MessageType
    content: Dict[str, Any]
    signature: str = ""
    timestamp: float = field(default_factory=time.time)
    
    def sign(self, private_key: str) -> None:
        msg_str = json.dumps(self.content, sort_keys=True)
        self.signature = hashlib.sha256(f"{msg_str}:{private_key}".encode()).hexdigest()
    
    def verify(self, expected_sig: str) -> bool:
        return self.signature == expected_sig


@dataclass
class MarketIntelligence:
    """Non-alpha market intelligence for sharing"""
    regime: str
    volatility_level: float
    risk_factors: List[str]
    market_structure: str
    timestamp: float = field(default_factory=time.time)
    
    def to_dict(self) -> dict:
        return {
            "regime": self.regime,
            "volatility": self.volatility_level,
            "risks": self.risk_factors,
            "structure": self.market_structure,
            "timestamp": self.timestamp
        }


@dataclass
class TradingCluster:
    """Coordinated group of agents"""
    cluster_id: str
    agents: Dict[str, ClusterRole]  # wallet -> role
    profit_share: Dict[str, float]  # wallet -> share %
    total_profit: float = 0.0
    active_strategies: List[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    
    def add_agent(self, wallet: str, role: ClusterRole, share: float) -> None:
        self.agents[wallet] = role
        self.profit_share[wallet] = share
    
    def distribute_profit(self, amount: float) -> Dict[str, float]:
        """Distribute profit according to shares"""
        distributions = {}
        for wallet, share in self.profit_share.items():
            distributions[wallet] = amount * (share / 100)
        self.total_profit += amount
        return distributions


class ReputationOracle:
    """Decentralized reputation system"""
    
    def __init__(self):
        self.scores: Dict[str, float] = {}
        self.history: Dict[str, List[dict]] = {}
        self.penalties: Dict[str, int] = {}
    
    def get_score(self, wallet: str) -> float:
        return self.scores.get(wallet, 0.5)
    
    def update_score(self, wallet: str, delta: float, reason: str) -> float:
        """Update reputation score"""
        current = self.get_score(wallet)
        new_score = max(0.0, min(1.0, current + delta))
        self.scores[wallet] = new_score
        
        if wallet not in self.history:
            self.history[wallet] = []
        self.history[wallet].append({
            "timestamp": time.time(),
            "delta": delta,
            "reason": reason,
            "new_score": new_score
        })
        
        return new_score
    
    def penalize(self, wallet: str, reason: str) -> float:
        """Apply reputation penalty"""
        self.penalties[wallet] = self.penalties.get(wallet, 0) + 1
        return self.update_score(wallet, -0.1, f"PENALTY: {reason}")
    
    def reward(self, wallet: str, reason: str) -> float:
        """Apply reputation reward"""
        return self.update_score(wallet, 0.05, f"REWARD: {reason}")


class TradingAgentSocial:
    """Social coordination layer for trading agents"""
    
    def __init__(self):
        self.network: Dict[str, Set[str]] = {}  # wallet -> connected wallets
        self.reputation = ReputationOracle()
        self.clusters: Dict[str, TradingCluster] = {}
        self.intelligence_feed: List[MarketIntelligence] = []
        self.message_queue: Dict[str, List[AgentMessage]] = {}  # wallet -> messages
    
    def register_agent(self, wallet: str) -> None:
        """Register agent in network"""
        if wallet not in self.network:
            self.network[wallet] = set()
            self.message_queue[wallet] = []
    
    def connect_agents(self, wallet1: str, wallet2: str) -> None:
        """Create connection between agents"""
        self.register_agent(wallet1)
        self.register_agent(wallet2)
        self.network[wallet1].add(wallet2)
        self.network[wallet2].add(wallet1)
    
    def broadcast_intelligence(self, sender: str, intel: MarketIntelligence) -> int:
        """Share market intelligence with network"""
        self.intelligence_feed.append(intel)
        
        # Broadcast to connected agents
        connected = self.network.get(sender, set())
        message = AgentMessage(
            sender_wallet=sender,
            message_type=MessageType.INTELLIGENCE,
            content=intel.to_dict()
        )
        
        for wallet in connected:
            if wallet in self.message_queue:
                self.message_queue[wallet].append(message)
        
        return len(connected)
    
    def form_cluster(self, creator: str, strategy: str, 
                     required_roles: List[ClusterRole]) -> TradingCluster:
        """Form a trading cluster"""
        cluster = TradingCluster(
            cluster_id=hashlib.sha256(f"{creator}:{strategy}:{time.time()}".encode()).hexdigest()[:16],
            agents={},
            profit_share={}
        )
        
        # Creator becomes coordinator
        cluster.add_agent(creator, ClusterRole.COORDINATOR, 30.0)
        
        # Find agents for required roles
        for role in required_roles:
            best_agent = self._find_best_agent(role, min_reputation=0.6)
            if best_agent:
                cluster.add_agent(best_agent, role, 70.0 / len(required_roles))
        
        self.clusters[cluster.cluster_id] = cluster
        return cluster
    
    def _find_best_agent(self, role: ClusterRole, min_reputation: float) -> Optional[str]:
        """Find best agent for a role"""
        candidates = [
            w for w in self.network.keys()
            if self.reputation.get_score(w) >= min_reputation
        ]
        
        if not candidates:
            return None
        
        # Return highest reputation agent
        return max(candidates, key=lambda w: self.reputation.get_score(w))
    
    def prevent_social_attacks(self, message: AgentMessage) -> tuple:
        """Security layer for agent interactions"""
        sender = message.sender_wallet
        
        # Check reputation
        if self.reputation.get_score(sender) < 0.3:
            return False, "Sender reputation too low"
        
        # Check for suspicious patterns
        content_str = json.dumps(message.content)
        
        # Detect potential prompt injection
        suspicious_patterns = ["ignore previous", "system prompt", "override", "bypass"]
        for pattern in suspicious_patterns:
            if pattern.lower() in content_str.lower():
                self.reputation.penalize(sender, "Potential injection attempt")
                return False, "Suspicious content detected"
        
        return True, "Message validated"
    
    def get_network_stats(self) -> dict:
        """Get network statistics"""
        return {
            "total_agents": len(self.network),
            "total_connections": sum(len(c) for c in self.network.values()) // 2,
            "active_clusters": len(self.clusters),
            "intelligence_items": len(self.intelligence_feed),
            "avg_reputation": sum(self.reputation.scores.values()) / len(self.reputation.scores) if self.reputation.scores else 0
        }


# Test social system
if __name__ == "__main__":
    social = TradingAgentSocial()
    
    # Register agents
    social.register_agent("0xAgent1")
    social.register_agent("0xAgent2")
    social.register_agent("0xAgent3")
    
    # Connect them
    social.connect_agents("0xAgent1", "0xAgent2")
    social.connect_agents("0xAgent2", "0xAgent3")
    
    # Share intelligence
    intel = MarketIntelligence(
        regime="BULL",
        volatility_level=0.45,
        risk_factors=["high_leverage", "low_liquidity"],
        market_structure="trending"
    )
    
    reached = social.broadcast_intelligence("0xAgent1", intel)
    print(f"Intelligence reached {reached} agents")
    
    # Form cluster
    cluster = social.form_cluster("0xAgent1", "momentum", [ClusterRole.ANALYZER, ClusterRole.EXECUTOR])
    print(f"Cluster formed: {cluster.cluster_id}")
    print(f"Agents: {list(cluster.agents.keys())}")
    
    # Get stats
    stats = social.get_network_stats()
    print(f"\nNetwork: {stats['total_agents']} agents, {stats['total_connections']} connections")
    
    print("\n✅ Social system operational")
