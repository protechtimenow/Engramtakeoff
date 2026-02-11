#!/usr/bin/env python3
"""
ENGRAM x Virtuals Protocol - Comprehensive Test Suite
Tests all 5 pillars: Identity, Commerce, Funding, Social, Intelligence
"""

import sys
import os
import unittest
import asyncio
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.agent import EngramVirtualsAgent, TradingDecision
from core.identity import AutonomousEngramAgent, AgentState, TradingHistory, ReputationScore
from core.commerce import TradingService, TradingServiceRegistry, ServiceType, ServiceStatus
from core.funding import AutonomousFunding, AgentToken, SurvivalContract, RevenueSource
from core.social import TradingAgentSocial, TradingCluster, ReputationOracle, MarketIntelligence
from core.intelligence import ModelAgnosticEngram, ModelRouter, SemanticCore, PatternMemory, ModelProvider


class TestPillar1Identity(unittest.TestCase):
    """Test Pillar 1: Identity - Persistent Trading Agent Personas"""
    
    def setUp(self):
        self.wallet = "0xTestWallet123456789"
        self.agent = EngramVirtualsAgent(self.wallet)
    
    def test_agent_creation(self):
        """Test agent is created with valid identity"""
        self.assertIsNotNone(self.agent.identity)
        self.assertEqual(self.agent.identity.wallet_address, self.wallet)
        self.assertIsNotNone(self.agent.identity.agent_id)
    
    def test_agent_id_format(self):
        """Test agent ID is 16 character hex string"""
        agent_id = self.agent.identity.agent_id
        self.assertEqual(len(agent_id), 16)
        self.assertTrue(all(c in "0123456789abcdef" for c in agent_id))
    
    def test_reputation_initialization(self):
        """Test reputation object exists"""
        self.assertIsNotNone(self.agent.identity.reputation)
        self.assertIsInstance(self.agent.identity.reputation, ReputationScore)
    
    def test_state_hash_computation(self):
        """Test state hash is computed"""
        self.assertIsNotNone(self.agent.identity.state_hash)
        self.assertTrue(len(self.agent.identity.state_hash) > 0)
    
    def test_trading_history_tracking(self):
        """Test trading history is tracked"""
        self.assertIsInstance(self.agent.identity.trading_history, list)
    
    def test_agent_state(self):
        """Test agent has valid state"""
        self.assertIsNotNone(self.agent.identity.state)
        self.assertIn(self.agent.identity.state, [AgentState.CREATED, AgentState.ACTIVE, AgentState.PAUSED])


class TestPillar2Commerce(unittest.TestCase):
    """Test Pillar 2: Commerce - Agent-to-Agent Trading Services"""
    
    def setUp(self):
        self.agent = EngramVirtualsAgent("0xTestCommerce")
        self.commerce = self.agent.commerce
    
    def test_commerce_manager_exists(self):
        """Test commerce manager is initialized"""
        self.assertIsNotNone(self.commerce)
    
    def test_service_registration(self):
        """Test services can be registered"""
        service = TradingService(
            service_id="test-001",
            service_type=ServiceType.MARKET_ANALYSIS,
            provider_wallet="0xTestCommerce",
            specialization=["crypto", "forex"],
            price=0.1,
            turnaround_seconds=30,
            success_rate=0.95,
            reputation_required=0.5,
            description="Test market analysis service"
        )
        result = self.commerce.register_service("0xTestCommerce", service)
        self.assertIsNotNone(result)
        services = self.commerce.services
        self.assertGreater(len(services), 0)  # Check services dict
    
    def test_service_discovery(self):
        """Test services can be discovered"""
        services = self.commerce.find_services(service_type=ServiceType.MARKET_ANALYSIS)
        self.assertIsInstance(services, list)
    
    def test_service_registry_exists(self):
        """Test service registry is available"""
        self.assertIsInstance(self.commerce, TradingServiceRegistry)


class TestPillar3Funding(unittest.TestCase):
    """Test Pillar 3: Funding - Self-Sustaining Trading Agents"""
    
    def setUp(self):
        self.agent = EngramVirtualsAgent("0xTestFunding")
        self.funding = self.agent.funding
    
    def test_funding_manager_exists(self):
        """Test funding manager is initialized"""
        self.assertIsNotNone(self.funding)
    
    def test_token_deployment(self):
        """Test agent token is deployed"""
        self.assertIsNotNone(self.funding.token)
        self.assertIsNotNone(self.funding.token.symbol)
    
    def test_survival_contract(self):
        """Test survival contract exists"""
        status = self.funding.get_funding_status()
        self.assertIn("survival_status", status)
    
    def test_revenue_tracking(self):
        """Test revenue is tracked"""
        status = self.funding.get_funding_status()
        self.assertIn("total_revenue", status)
    
    def test_funding_status_structure(self):
        """Test funding status has all required fields"""
        status = self.funding.get_funding_status()
        required_fields = ["token_symbol", "token_supply", "survival_balance", "total_revenue"]
        for field in required_fields:
            self.assertIn(field, status)


class TestPillar4Social(unittest.TestCase):
    """Test Pillar 4: Social - Agent Trading Networks"""
    
    def setUp(self):
        self.agent = EngramVirtualsAgent("0xTestSocial")
        self.social = self.agent.social
    
    def test_social_manager_exists(self):
        """Test social manager is initialized"""
        self.assertIsNotNone(self.social)
    
    def test_network_stats(self):
        """Test network statistics are available"""
        stats = self.social.get_network_stats()
        self.assertIn("total_agents", stats)
        self.assertIn("total_connections", stats)
    
    def test_social_is_trading_agent_social(self):
        """Test social is TradingAgentSocial instance"""
        self.assertIsInstance(self.social, TradingAgentSocial)


class TestPillar5Intelligence(unittest.TestCase):
    """Test Pillar 5: Intelligence - Model-Agnostic ENGRAM Core"""
    
    def setUp(self):
        self.agent = EngramVirtualsAgent("0xTestIntelligence")
        self.intelligence = self.agent.intelligence
    
    def test_intelligence_manager_exists(self):
        """Test intelligence manager is initialized"""
        self.assertIsNotNone(self.intelligence)
    
    def test_semantic_core(self):
        """Test semantic core is initialized"""
        self.assertIsNotNone(self.intelligence.semantic_core)
    
    def test_pattern_memory(self):
        """Test pattern memory is available"""
        self.assertIsNotNone(self.intelligence.pattern_memory)
    
    def test_intelligence_is_model_agnostic(self):
        """Test intelligence is ModelAgnosticEngram instance"""
        self.assertIsInstance(self.intelligence, ModelAgnosticEngram)


class TestIntegratedAgent(unittest.TestCase):
    """Test full agent integration"""
    
    def setUp(self):
        self.agent = EngramVirtualsAgent("0xIntegratedTest")
    
    def test_all_pillars_connected(self):
        """Test all 5 pillars are connected"""
        self.assertIsNotNone(self.agent.identity)
        self.assertIsNotNone(self.agent.commerce)
        self.assertIsNotNone(self.agent.funding)
        self.assertIsNotNone(self.agent.social)
        self.assertIsNotNone(self.agent.intelligence)
    
    def test_trading_decision(self):
        """Test agent can make trading decisions"""
        async def run_test():
            decision = await self.agent.make_trading_decision(
                pair="BTC/USD",
                price=69000.0,
                change_24h=2.5
            )
            return decision
        
        decision = asyncio.run(run_test())
        self.assertIsNotNone(decision)
        self.assertIsInstance(decision, TradingDecision)
    
    def test_decision_has_signature(self):
        """Test trading decisions include signature"""
        async def run_test():
            decision = await self.agent.make_trading_decision(
                pair="ETH/USD",
                price=3500.0,
                change_24h=-1.5
            )
            return decision
        
        decision = asyncio.run(run_test())
        self.assertIsNotNone(decision.signature)


class TestTradingSignals(unittest.TestCase):
    """Test trading signal generation"""
    
    def setUp(self):
        self.agent = EngramVirtualsAgent("0xSignalTest")
    
    def test_signal_structure(self):
        """Test signal has required fields"""
        async def run_test():
            signal = await self.agent.make_trading_decision(
                pair="BTC/USD",
                price=69000.0,
                change_24h=2.5
            )
            return signal
        
        signal = asyncio.run(run_test())
        signal_dict = signal.to_dict()
        required_fields = ["action", "entry", "confidence", "regime", "leverage"]
        for field in required_fields:
            self.assertIn(field, signal_dict, f"Missing field: {field}")
    
    def test_signal_actions_valid(self):
        """Test signal actions are valid"""
        valid_actions = ["EXECUTE", "HOLD", "WAIT"]
        
        async def run_test():
            signal = await self.agent.make_trading_decision(
                pair="SOL/USD",
                price=150.0,
                change_24h=5.0
            )
            return signal
        
        signal = asyncio.run(run_test())
        self.assertIn(signal.action, valid_actions)
    
    def test_confidence_range(self):
        """Test confidence is between 0 and 100"""
        async def run_test():
            signal = await self.agent.make_trading_decision(
                pair="ETH/USD",
                price=3500.0,
                change_24h=1.0
            )
            return signal
        
        signal = asyncio.run(run_test())
        self.assertGreaterEqual(signal.confidence, 0)
        self.assertLessEqual(signal.confidence, 100)


def run_tests():
    """Run all tests and return results"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestPillar1Identity))
    suite.addTests(loader.loadTestsFromTestCase(TestPillar2Commerce))
    suite.addTests(loader.loadTestsFromTestCase(TestPillar3Funding))
    suite.addTests(loader.loadTestsFromTestCase(TestPillar4Social))
    suite.addTests(loader.loadTestsFromTestCase(TestPillar5Intelligence))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegratedAgent))
    suite.addTests(loader.loadTestsFromTestCase(TestTradingSignals))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == "__main__":
    print("="*60)
    print("ENGRAM x Virtuals Protocol - Test Suite")
    print("="*60)
    print(f"Started: {datetime.now().isoformat()}")
    print()
    
    result = run_tests()
    
    print()
    print("="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Tests Run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print()
        print("ALL TESTS PASSED - SYSTEM READY FOR PRODUCTION")
        sys.exit(0)
    else:
        print()
        print("SOME TESTS FAILED - REVIEW ABOVE FOR DETAILS")
        sys.exit(1)
