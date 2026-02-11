"""Core modules for ENGRAM x Virtuals Protocol"""
from .engram import Engram
from .identity import IdentityManager
from .commerce import CommerceLayer
from .funding import FundingManager
from .social import SocialCoordinator
from .intelligence import IntelligenceCore
from .agent import VirtualsAgent

__all__ = [
    'Engram',
    'IdentityManager', 
    'CommerceLayer',
    'FundingManager',
    'SocialCoordinator',
    'IntelligenceCore',
    'VirtualsAgent'
]
