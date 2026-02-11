"""Unified ENGRAM-Virtuals Autonomous Trading Agent

@desc: Complete autonomous agent integrating all 5 pillars
@version: 1.0.0
"""
import sys
sys.path.insert(0, '/a0/knowledge/custom/virtuals')

import asyncio
import time
from typing import Optional, Dict, Any, List
from dataclasses import dataclass

# Import all pillars
from core.identity import AutonomousEngramAgent, TradingHistory, AgentState
from core.commerce import TradingServiceRegistry, TradingService, ServiceType, ServiceJob
from core.funding import AutonomousFunding, RevenueSource
from core.social import TradingAgentSocial, MarketIntelligence, ClusterRole
from core.intelligence import ModelAgnosticEngram, TaskType, AnalysisResult


@dataclass
class TradingDecision:
    """Complete trading decision with all metadata"""
    pair: str
    action: str
    entry_price: float
    stop_loss: float
    take_profit: float
    confidence: float
    regime: str
    leverage: float
    position_size: float
    risk_reward: float
    model_used: str
    signature: str
    timestamp: float
    
    def to_dict(self) -> dict:
        return {
            "pair": self.pair,
            "action": self.action,
            "entry": self.entry_price,
            "stop_loss": self.stop_loss,
            "take_profit": self.take_profit,
            "confidence": self.confidence,
            "regime": self.regime,
            "leverage": self.leverage,
            "position_size": self.position_size,
            "risk_reward": self.risk_reward,
            "model": self.model_used,
            "signature": self.signature[:16] + "...",
            "timestamp": self.timestamp
        }


class EngramVirtualsAgent:
    """Complete autonomous trading agent with all 5 pillars"""
    
    def __init__(self, wallet_address: str, private_key: str = None):
        # Pillar 1: Identity
        self.identity = AutonomousEngramAgent(wallet_address, private_key)
        
        # Pillar 2: Commerce
        self.commerce = TradingServiceRegistry()
        
        # Pillar 3: Funding
        self.funding = AutonomousFunding(wallet_address)
        
        # Pillar 4: Social
        self.social = TradingAgentSocial()
        self.social.register_agent(wallet_address)
        
        # Pillar 5: Intelligence
        self.intelligence = ModelAgnosticEngram()
        
        # State
        self.active_positions: Dict[str, dict] = {}
        self.decision_history: List[TradingDecision] = []
        
        # Register as service provider
        self._register_services()
    
    def _register_services(self):
        """Register agent's services on the marketplace"""
        services = [
            TradingService(
                service_id="",
                service_type=ServiceType.MARKET_ANALYSIS,
                provider_wallet=self.identity.wallet_address,
                specialization=["crypto", "forex", "BTC", "ETH"],
                price=0.005,
                turnaround_seconds=10,
                success_rate=0.85,
                reputation_required=0.5,
                description="ENGRAM semantic regime detection"
            ),
            TradingService(
                service_id="",
                service_type=ServiceType.SIGNAL_GENERATION,
                provider_wallet=self.identity.wallet_address,
                specialization=["crypto", "BTC", "ETH", "SOL"],
                price=0.01,
                turnaround_seconds=15,
                success_rate=0.80,
                reputation_required=0.6,
                description="AI-powered trading signals with risk management"
            )
        ]
        
        for service in services:
            self.commerce.register_service(self.identity.wallet_address, service)
    
    async def analyze_market(self, pair: str, price: float, change_24h: float) -> Dict:
        """Full market analysis using intelligence pillar"""
        market_data = {
            "pair": pair,
            "price": price,
            "change_24h": change_24h
        }
        
        # Get regime detection
        regime_result = await self.intelligence.analyze(
            TaskType.REGIME_DETECTION,
            market_data
        )
        
        # Get signal generation
        signal_result = await self.intelligence.analyze(
            TaskType.SIGNAL_GENERATION,
            market_data
        )
        
        return {
            "regime": regime_result.result,
            "signal": signal_result.result,
            "confidence": (regime_result.confidence + signal_result.confidence) / 2,
            "model": signal_result.model_used
        }
    
    async def make_trading_decision(
        self,
        pair: str,
        price: float,
        change_24h: float,
        capital: float = 10000
    ) -> TradingDecision:
        """Make a complete trading decision with all pillars"""
        
        # Analyze market
        analysis = await self.analyze_market(pair, price, change_24h)
        
        # Extract signal data
        signal = analysis["signal"]
        regime = analysis["regime"]
        
        # Calculate risk parameters
        action = signal.get("signal", "HOLD")
        entry = signal.get("entry", price)
        stop_loss = signal.get("stop_loss", price * 0.97)
        take_profit = signal.get("take_profit", price * 1.06)
        
        # Calculate position size (Kelly-based)
        confidence = analysis["confidence"]
        kelly_fraction = min(0.25, (confidence - 0.5) * 2)  # Max 25%
        position_size = capital * kelly_fraction
        
        # Calculate leverage based on regime
        leverage = 1.0
        if regime["regime"] in ["STRONG_BULL", "STRONG_BEAR"]:
            leverage = 3.0
        elif regime["regime"] in ["BULL", "BEAR"]:
            leverage = 2.0
        
        # Risk-reward ratio
        risk = abs(entry - stop_loss)
        reward = abs(take_profit - entry)
        risk_reward = reward / risk if risk > 0 else 0
        
        # Create decision
        decision = TradingDecision(
            pair=pair,
            action=action,
            entry_price=entry,
            stop_loss=stop_loss,
            take_profit=take_profit,
            confidence=confidence,
            regime=regime["regime"],
            leverage=leverage,
            position_size=position_size,
            risk_reward=risk_reward,
            model_used=analysis["model"],
            signature="",
            timestamp=time.time()
        )
        
        # Sign decision with identity pillar
        decision.signature = self.identity.sign_decision(decision.to_dict())
        
        # Record in history
        self.decision_history.append(decision)
        
        return decision
    
    def execute_trade(self, decision: TradingDecision) -> dict:
        """Execute trade and update all pillars"""
        if decision.action == "HOLD":
            return {"status": "skipped", "reason": "HOLD signal"}
        
        # Record trade in identity
        trade = TradingHistory(
            timestamp=decision.timestamp,
            pair=decision.pair,
            action=decision.action,
            entry_price=decision.entry_price,
            exit_price=None,
            pnl=0.0,
            confidence=decision.confidence,
            regime=decision.regime
        )
        
        proof = self.identity.record_trade(trade)
        
        # Add to active positions
        self.active_positions[decision.pair] = {
            "action": decision.action,
            "entry": decision.entry_price,
            "stop_loss": decision.stop_loss,
            "take_profit": decision.take_profit,
            "size": decision.position_size,
            "leverage": decision.leverage,
            "proof": proof
        }
        
        # Share intelligence with network
        intel = MarketIntelligence(
            regime=decision.regime,
            volatility_level=0.5,
            risk_factors=["market_exposure"],
            market_structure="executed_trade"
        )
        self.social.broadcast_intelligence(self.identity.wallet_address, intel)
        
        return {
            "status": "executed",
            "pair": decision.pair,
            "action": decision.action,
            "size": decision.position_size,
            "leverage": decision.leverage,
            "proof": proof[:16] + "..."
        }
    
    def close_position(self, pair: str, exit_price: float) -> dict:
        """Close position and update all pillars"""
        if pair not in self.active_positions:
            return {"status": "error", "reason": "No active position"}
        
        position = self.active_positions[pair]
        
        # Calculate PnL
        if position["action"] == "BUY":
            pnl = (exit_price - position["entry"]) * position["size"] / position["entry"]
        else:
            pnl = (position["entry"] - exit_price) * position["size"] / position["entry"]
        
        pnl *= position["leverage"]
        
        # Update funding
        if pnl > 0:
            self.funding.process_revenue_cycle(trading_profit=pnl * 0.1)  # 10% to agent
        
        # Remove position
        del self.active_positions[pair]
        
        return {
            "status": "closed",
            "pair": pair,
            "pnl": pnl,
            "exit_price": exit_price
        }
    
    def get_full_status(self) -> dict:
        """Get complete agent status across all pillars"""
        return {
            "identity": self.identity.get_identity_proof(),
            "funding": self.funding.get_funding_status(),
            "social": self.social.get_network_stats(),
            "intelligence": self.intelligence.get_intelligence_stats(),
            "commerce": {
                "services_offered": len(self.commerce.provider_services.get(self.identity.wallet_address, [])),
                "active_positions": len(self.active_positions),
                "decisions_made": len(self.decision_history)
            }
        }
    
    async def run_autonomous_cycle(self, market_data: Dict[str, Dict]) -> dict:
        """Run one autonomous trading cycle"""
        results = {}
        
        for pair, data in market_data.items():
            decision = await self.make_trading_decision(
                pair=pair,
                price=data["price"],
                change_24h=data["change_24h"]
            )
            
            if decision.action != "HOLD":
                execution = self.execute_trade(decision)
                results[pair] = {
                    "decision": decision.to_dict(),
                    "execution": execution
                }
            else:
                results[pair] = {"decision": decision.to_dict(), "execution": {"status": "hold"}}
        
        return results


# Test the unified agent
if __name__ == "__main__":
    async def test():
        agent = EngramVirtualsAgent("0x742d35Cc6634C0532925a3b844Bc9e7595f8C2dF")
        
        print("=== ENGRAM x Virtuals Agent ===")
        print(f"Agent ID: {agent.identity.agent_id}")
        print(f"Wallet: {agent.identity.wallet_address}")
        print(f"Token: {agent.funding.token.symbol}")
        print()
        
        # Make a trading decision
        decision = await agent.make_trading_decision(
            pair="BTC/USD",
            price=69000,
            change_24h=3.5
        )
        
        print("Trading Decision:")
        print(f"  Action: {decision.action}")
        print(f"  Entry: ${decision.entry_price:,.2f}")
        print(f"  Stop Loss: ${decision.stop_loss:,.2f}")
        print(f"  Take Profit: ${decision.take_profit:,.2f}")
        print(f"  Confidence: {decision.confidence:.1%}")
        print(f"  Regime: {decision.regime}")
        print(f"  Leverage: {decision.leverage}x")
        print(f"  Position Size: ${decision.position_size:,.2f}")
        print()
        
        # Get full status
        status = agent.get_full_status()
        print("Agent Status:")
        print(f"  Reputation: {status['identity']['reputation_score']:.2f}")
        print(f"  Days Remaining: {status['funding']['days_remaining']:.1f}")
        print(f"  Network Agents: {status['social']['total_agents']}")
        print(f"  Models Available: {status['intelligence']['models_available']}")
        
        print("\n✅ Unified agent operational")
    
    asyncio.run(test())
