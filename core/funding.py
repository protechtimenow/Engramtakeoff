"""Pillar 3: Funding - Self-Sustaining Trading Agents

@desc: Economic model for autonomous agent sustainability
@version: 1.0.0
"""
import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from enum import Enum


class RevenueSource(Enum):
    TRADING_PROFITS = "trading_profits"
    SIGNAL_SALES = "signal_sales"
    TOKEN_FEES = "token_fees"
    SUBSCRIPTIONS = "subscriptions"
    ANALYSIS_SERVICES = "analysis_services"


@dataclass
class AgentToken:
    """ERC-20 token for agent funding"""
    name: str
    symbol: str
    total_supply: int
    agent_wallet: str
    contract_address: Optional[str] = None
    holders: Dict[str, int] = field(default_factory=dict)
    trading_fees: float = 0.0
    revenue_share_pool: float = 0.0
    governance_enabled: bool = True
    
    def __post_init__(self):
        # Creator gets initial allocation
        self.holders[self.agent_wallet] = int(self.total_supply * 0.4)
        # Reserve for liquidity
        self.holders["RESERVE"] = int(self.total_supply * 0.3)
        # Community allocation
        self.holders["COMMUNITY"] = int(self.total_supply * 0.3)
    
    def transfer(self, from_addr: str, to_addr: str, amount: int) -> bool:
        """Transfer tokens between holders"""
        if from_addr not in self.holders or self.holders[from_addr] < amount:
            return False
        
        self.holders[from_addr] -= amount
        if to_addr not in self.holders:
            self.holders[to_addr] = 0
        self.holders[to_addr] += amount
        
        # Collect 0.3% trading fee
        fee = int(amount * 0.003)
        self.trading_fees += fee / self.total_supply
        
        return True
    
    def distribute_profits(self, amount: float) -> Dict[str, float]:
        """Distribute profits to token holders"""
        distributions = {}
        for holder, balance in self.holders.items():
            if holder in ["RESERVE", "COMMUNITY"]:
                continue
            share = balance / self.total_supply
            distribution = amount * share
            distributions[holder] = distribution
        
        self.revenue_share_pool += amount
        return distributions


@dataclass
class SurvivalContract:
    """Smart contract ensuring agent survival"""
    agent_wallet: str
    daily_cost_eth: float = 0.01
    balance: float = 0.0
    warning_threshold: float = 0.05
    emergency_threshold: float = 0.01
    auto_topup_enabled: bool = True
    created_at: float = field(default_factory=time.time)
    
    def deposit(self, amount: float) -> float:
        """Add funds to survival contract"""
        self.balance += amount
        return self.balance
    
    def pay_compute(self) -> tuple:
        """Pay daily compute costs"""
        if self.balance < self.daily_cost_eth:
            return False, "Insufficient funds for compute"
        
        self.balance -= self.daily_cost_eth
        return True, f"Paid {self.daily_cost_eth} ETH for compute"
    
    def check_health(self) -> dict:
        """Check survival contract health"""
        days_remaining = self.balance / self.daily_cost_eth if self.daily_cost_eth > 0 else 0
        
        status = "healthy"
        if days_remaining < 1:
            status = "critical"
        elif days_remaining < 3:
            status = "warning"
        
        return {
            "status": status,
            "balance": self.balance,
            "days_remaining": days_remaining,
            "daily_cost": self.daily_cost_eth
        }
    
    def should_emergency_shutdown(self) -> bool:
        """Check if agent should shut down"""
        return self.balance < self.emergency_threshold


class AutonomousFunding:
    """Self-sustaining economic model for trading agents"""
    
    def __init__(self, agent_wallet: str):
        self.agent_wallet = agent_wallet
        
        # Deploy agent token
        self.token = AgentToken(
            name=f"ENGRAM-{agent_wallet[:8]}",
            symbol=f"ENG{agent_wallet[:4]}",
            total_supply=1_000_000,
            agent_wallet=agent_wallet
        )
        
        # Create survival contract
        self.survival = SurvivalContract(agent_wallet=agent_wallet)
        
        # Revenue tracking
        self.revenue_history: List[Dict] = []
        self.total_revenue = 0.0
        self.total_distributed = 0.0
    
    def record_revenue(self, source: RevenueSource, amount: float) -> None:
        """Record revenue from a source"""
        record = {
            "timestamp": time.time(),
            "source": source.value,
            "amount": amount
        }
        self.revenue_history.append(record)
        self.total_revenue += amount
    
    async def generate_revenue_report(self) -> dict:
        """Generate comprehensive revenue report"""
        by_source = {}
        for record in self.revenue_history:
            source = record["source"]
            by_source[source] = by_source.get(source, 0) + record["amount"]
        
        return {
            "agent_wallet": self.agent_wallet,
            "total_revenue": self.total_revenue,
            "by_source": by_source,
            "token": {
                "symbol": self.token.symbol,
                "holders": len(self.token.holders),
                "trading_fees": self.token.trading_fees,
                "distributed": self.token.revenue_share_pool
            },
            "survival": self.survival.check_health()
        }
    
    def process_revenue_cycle(self, trading_profit: float = 0, signal_revenue: float = 0,
                               token_fees: float = 0, subscription_revenue: float = 0) -> dict:
        """Process a revenue cycle"""
        # Record all revenue sources
        if trading_profit > 0:
            self.record_revenue(RevenueSource.TRADING_PROFITS, trading_profit)
        if signal_revenue > 0:
            self.record_revenue(RevenueSource.SIGNAL_SALES, signal_revenue)
        if token_fees > 0:
            self.record_revenue(RevenueSource.TOKEN_FEES, token_fees)
        if subscription_revenue > 0:
            self.record_revenue(RevenueSource.SUBSCRIPTIONS, subscription_revenue)
        
        total = trading_profit + signal_revenue + token_fees + subscription_revenue
        
        # Pay operating costs (30%)
        operating_costs = total * 0.3
        self.survival.deposit(operating_costs)
        
        # Distribute to token holders (70%)
        holder_share = total * 0.7
        distributions = self.token.distribute_profits(holder_share)
        self.total_distributed += holder_share
        
        return {
            "total_revenue": total,
            "operating_costs": operating_costs,
            "holder_distributions": distributions,
            "survival_balance": self.survival.balance
        }
    
    def get_funding_status(self) -> dict:
        """Get current funding status"""
        health = self.survival.check_health()
        
        return {
            "agent": self.agent_wallet,
            "token_symbol": self.token.symbol,
            "token_supply": self.token.total_supply,
            "token_holders": len(self.token.holders),
            "survival_status": health["status"],
            "survival_balance": health["balance"],
            "days_remaining": health["days_remaining"],
            "total_revenue": self.total_revenue,
            "total_distributed": self.total_distributed
        }


# Test funding system
if __name__ == "__main__":
    funding = AutonomousFunding("0xAgentWallet123")
    
    print(f"Token: {funding.token.symbol}")
    print(f"Supply: {funding.token.total_supply:,}")
    
    # Process revenue
    result = funding.process_revenue_cycle(
        trading_profit=0.5,
        signal_revenue=0.2,
        token_fees=0.05,
        subscription_revenue=0.1
    )
    
    print(f"\nRevenue Cycle:")
    print(f"  Total: {result['total_revenue']:.3f} ETH")
    print(f"  To Survival: {result['operating_costs']:.3f} ETH")
    print(f"  To Holders: {sum(result['holder_distributions'].values()):.3f} ETH")
    
    status = funding.get_funding_status()
    print(f"\nSurvival: {status['days_remaining']:.1f} days remaining")
    
    print("\n✅ Funding system operational")
