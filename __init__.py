"""ENGRAM x Virtuals Protocol Integration"""
from core.identity import AutonomousEngramAgent
from core.commerce import TradingServiceRegistry
from core.funding import AutonomousFunding
from core.social import TradingAgentSocial
from core.intelligence import ModelAgnosticEngram
from core.agent import EngramVirtualsAgent

__all__ = [
    'AutonomousEngramAgent',
    'TradingServiceRegistry',
    'AutonomousFunding',
    'TradingAgentSocial',
    'ModelAgnosticEngram',
    'EngramVirtualsAgent'
]
