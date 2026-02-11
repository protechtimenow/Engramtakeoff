"""Pillar 2: Commerce - Agent-to-Agent Trading Services

@desc: ACP-compliant trading service marketplace
@version: 1.0.0
"""
import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List, Callable
from enum import Enum


class ServiceType(Enum):
    MARKET_ANALYSIS = "market_analysis"
    SIGNAL_GENERATION = "signal_generation"
    RISK_ASSESSMENT = "risk_assessment"
    PORTFOLIO_MANAGEMENT = "portfolio_management"
    BACKTESTING = "backtesting"
    EXECUTION = "execution"


class ServiceStatus(Enum):
    AVAILABLE = "available"
    BUSY = "busy"
    OFFLINE = "offline"


@dataclass
class TradingService:
    """Trading service specification"""
    service_id: str
    service_type: ServiceType
    provider_wallet: str
    specialization: List[str]  # e.g., ["BTC", "ETH", "crypto"]
    price: float  # in ETH
    turnaround_seconds: int
    success_rate: float
    reputation_required: float
    description: str
    status: ServiceStatus = ServiceStatus.AVAILABLE
    total_jobs: int = 0
    completed_jobs: int = 0
    
    def to_dict(self) -> dict:
        return {
            "service_id": self.service_id,
            "type": self.service_type.value,
            "provider": self.provider_wallet,
            "specialization": self.specialization,
            "price": self.price,
            "turnaround": self.turnaround_seconds,
            "success_rate": self.success_rate,
            "reputation_required": self.reputation_required,
            "status": self.status.value
        }


@dataclass
class ServiceJob:
    """Job specification for agent-to-agent commerce"""
    job_id: str
    buyer_wallet: str
    seller_wallet: str
    service: TradingService
    spec: Dict[str, Any]
    payment: float
    escrow_address: Optional[str] = None
    status: str = "pending"
    result: Optional[Dict] = None
    created_at: float = field(default_factory=time.time)
    completed_at: Optional[float] = None
    
    def to_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "buyer": self.buyer_wallet,
            "seller": self.seller_wallet,
            "service": self.service.service_id,
            "payment": self.payment,
            "status": self.status
        }


class TradingServiceRegistry:
    """ACP-compliant trading service marketplace"""
    
    def __init__(self):
        self.services: Dict[str, TradingService] = {}
        self.jobs: Dict[str, ServiceJob] = {}
        self.provider_services: Dict[str, List[str]] = {}  # wallet -> service_ids
        self.escrow_balance: Dict[str, float] = {}
    
    def register_service(self, provider_wallet: str, service: TradingService) -> str:
        """Register a trading service on the marketplace"""
        service.service_id = hashlib.sha256(
            f"{provider_wallet}:{service.service_type.value}:{time.time()}".encode()
        ).hexdigest()[:16]
        
        service.provider_wallet = provider_wallet
        self.services[service.service_id] = service
        
        if provider_wallet not in self.provider_services:
            self.provider_services[provider_wallet] = []
        self.provider_services[provider_wallet].append(service.service_id)
        
        return service.service_id
    
    def find_services(
        self,
        service_type: ServiceType = None,
        specialization: str = None,
        min_reputation: float = 0.0,
        max_price: float = None,
        max_turnaround: int = None
    ) -> List[TradingService]:
        """Discover services matching criteria"""
        results = []
        
        for service in self.services.values():
            if service.status != ServiceStatus.AVAILABLE:
                continue
            
            if service_type and service.service_type != service_type:
                continue
            
            if specialization and specialization not in service.specialization:
                continue
            
            if service.reputation_required > min_reputation:
                continue
            
            if max_price and service.price > max_price:
                continue
            
            if max_turnaround and service.turnaround_seconds > max_turnaround:
                continue
            
            results.append(service)
        
        # Sort by success rate and reputation
        results.sort(key=lambda s: s.success_rate, reverse=True)
        return results
    
    def create_escrow(self, buyer: str, seller: str, amount: float, job_spec: dict) -> str:
        """Create trustless escrow for job payment"""
        escrow_id = hashlib.sha256(
            f"{buyer}:{seller}:{amount}:{time.time()}".encode()
        ).hexdigest()[:16]
        
        self.escrow_balance[escrow_id] = amount
        return escrow_id
    
    def procure_service(
        self,
        buyer_wallet: str,
        service: TradingService,
        job_spec: Dict[str, Any]
    ) -> ServiceJob:
        """Procure a service from another agent"""
        # Create job
        job = ServiceJob(
            job_id=hashlib.sha256(f"{buyer_wallet}:{service.service_id}:{time.time()}".encode()).hexdigest()[:16],
            buyer_wallet=buyer_wallet,
            seller_wallet=service.provider_wallet,
            service=service,
            spec=job_spec,
            payment=service.price
        )
        
        # Create escrow
        job.escrow_address = self.create_escrow(
            buyer_wallet,
            service.provider_wallet,
            service.price,
            job_spec
        )
        
        job.status = "escrow_created"
        self.jobs[job.job_id] = job
        
        return job
    
    def submit_result(self, job_id: str, result: Dict[str, Any]) -> bool:
        """Submit job result and release payment"""
        if job_id not in self.jobs:
            return False
        
        job = self.jobs[job_id]
        job.result = result
        job.status = "completed"
        job.completed_at = time.time()
        
        # Release escrow
        if job.escrow_address in self.escrow_balance:
            del self.escrow_balance[job.escrow_address]
        
        # Update service stats
        service = job.service
        service.total_jobs += 1
        service.completed_jobs += 1
        
        return True
    
    def get_provider_stats(self, wallet: str) -> dict:
        """Get statistics for a service provider"""
        service_ids = self.provider_services.get(wallet, [])
        services = [self.services[sid] for sid in service_ids if sid in self.services]
        
        total_jobs = sum(s.total_jobs for s in services)
        completed = sum(s.completed_jobs for s in services)
        total_revenue = sum(s.price * s.completed_jobs for s in services)
        
        return {
            "wallet": wallet,
            "services_offered": len(services),
            "total_jobs": total_jobs,
            "completed_jobs": completed,
            "completion_rate": completed / total_jobs if total_jobs > 0 else 0,
            "total_revenue_eth": total_revenue
        }


# Test commerce system
if __name__ == "__main__":
    registry = TradingServiceRegistry()
    
    # Register a service
    service = TradingService(
        service_id="",
        service_type=ServiceType.MARKET_ANALYSIS,
        provider_wallet="0xProvider123",
        specialization=["BTC", "ETH", "crypto"],
        price=0.01,
        turnaround_seconds=30,
        success_rate=0.85,
        reputation_required=0.7,
        description="Semantic regime detection for crypto pairs"
    )
    
    sid = registry.register_service("0xProvider123", service)
    print(f"Service registered: {sid}")
    
    # Find services
    found = registry.find_services(
        service_type=ServiceType.MARKET_ANALYSIS,
        specialization="BTC"
    )
    print(f"Found {len(found)} services")
    
    # Procure service
    job = registry.procure_service(
        "0xBuyer456",
        found[0],
        {"pair": "BTC/USD", "analysis_type": "regime_detection"}
    )
    print(f"Job created: {job.job_id}")
    print(f"Escrow: {job.escrow_address}")
    
    # Submit result
    registry.submit_result(job.job_id, {"regime": "BULL", "confidence": 0.82})
    print(f"Job completed!")
    
    print("\n✅ Commerce system operational")
