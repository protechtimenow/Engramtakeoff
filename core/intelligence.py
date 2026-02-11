"""Pillar 5: Intelligence - Model-Agnostic ENGRAM Core

@desc: ENGRAM core that works with any AI model
@version: 1.0.0
"""
import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List, Callable
from enum import Enum


class ModelProvider(Enum):
    GROQ = "groq"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    LOCAL = "local"
    OPENROUTER = "openrouter"


class TaskType(Enum):
    REGIME_DETECTION = "regime_detection"
    SIGNAL_GENERATION = "signal_generation"
    RISK_ASSESSMENT = "risk_assessment"
    PATTERN_RECOGNITION = "pattern_recognition"
    SENTIMENT_ANALYSIS = "sentiment_analysis"


@dataclass
class ModelConfig:
    """Configuration for an AI model"""
    provider: ModelProvider
    model_name: str
    context_length: int
    cost_per_1k_tokens: float
    avg_latency_ms: int
    strengths: List[TaskType] = field(default_factory=list)
    reputation_score: float = 0.8
    
    def to_dict(self) -> dict:
        return {
            "provider": self.provider.value,
            "model": self.model_name,
            "context": self.context_length,
            "cost": self.cost_per_1k_tokens,
            "latency": self.avg_latency_ms
        }


@dataclass
class AnalysisResult:
    """Model-independent analysis result"""
    task_type: TaskType
    result: Dict[str, Any]
    confidence: float
    model_used: str
    latency_ms: int
    tokens_used: int
    timestamp: float = field(default_factory=time.time)
    
    def to_dict(self) -> dict:
        return {
            "task": self.task_type.value,
            "result": self.result,
            "confidence": self.confidence,
            "model": self.model_used,
            "latency_ms": self.latency_ms
        }


class ModelRouter:
    """Intelligent model selection and routing"""
    
    def __init__(self):
        self.models: Dict[str, ModelConfig] = {}
        self.performance_history: Dict[str, List[dict]] = {}
        self._register_default_models()
    
    def _register_default_models(self):
        """Register available models"""
        defaults = [
            ModelConfig(ModelProvider.GROQ, "llama-3.3-70b-versatile", 8192, 0.0001, 200,
                       [TaskType.REGIME_DETECTION, TaskType.SIGNAL_GENERATION]),
            ModelConfig(ModelProvider.GROQ, "llama-3.1-8b-instant", 8192, 0.00001, 50,
                       [TaskType.SENTIMENT_ANALYSIS]),
            ModelConfig(ModelProvider.GOOGLE, "gemini-2.0-flash", 1_000_000, 0.0, 300,
                       [TaskType.PATTERN_RECOGNITION]),
            ModelConfig(ModelProvider.OPENROUTER, "nvidia/nemotron-nano-12b-v2-vl:free", 4096, 0.0, 500,
                       [TaskType.PATTERN_RECOGNITION]),
        ]
        
        for model in defaults:
            self.models[model.model_name] = model
    
    def add_model(self, config: ModelConfig) -> None:
        """Add a new model to the router"""
        self.models[config.model_name] = config
    
    def select_optimal_model(
        self,
        task_type: TaskType,
        budget: float = 0.01,
        max_latency: int = 5000,
        min_reputation: float = 0.5
    ) -> Optional[ModelConfig]:
        """Select best model for task"""
        candidates = []
        
        for name, config in self.models.items():
            # Check constraints
            if config.cost_per_1k_tokens > budget:
                continue
            if config.avg_latency_ms > max_latency:
                continue
            if config.reputation_score < min_reputation:
                continue
            
            # Score based on task fit
            score = 0.0
            if task_type in config.strengths:
                score += 0.5
            score += config.reputation_score * 0.3
            score += (1 - config.cost_per_1k_tokens / budget) * 0.2
            
            candidates.append((config, score))
        
        if not candidates:
            return None
        
        # Return highest scored model
        return max(candidates, key=lambda x: x[1])[0]
    
    def record_performance(self, model_name: str, success: bool, latency: int, quality_score: float):
        """Record model performance for future routing decisions"""
        if model_name not in self.performance_history:
            self.performance_history[model_name] = []
        
        self.performance_history[model_name].append({
            "timestamp": time.time(),
            "success": success,
            "latency": latency,
            "quality": quality_score
        })
        
        # Update reputation
        if model_name in self.models:
            history = self.performance_history[model_name]
            if len(history) >= 5:
                recent = history[-10:]
                success_rate = sum(1 for h in recent if h["success"]) / len(recent)
                self.models[model_name].reputation_score = success_rate


class SemanticCore:
    """Model-independent semantic memory and pattern storage"""
    
    def __init__(self):
        self.patterns: Dict[str, dict] = {}
        self.market_knowledge: Dict[str, dict] = {}
        self.analysis_history: List[AnalysisResult] = []
    
    def store_analysis(self, result: AnalysisResult) -> str:
        """Store analysis result in model-independent format"""
        key = hashlib.sha256(
            f"{result.task_type.value}:{result.timestamp}".encode()
        ).hexdigest()[:16]
        
        self.analysis_history.append(result)
        return key
    
    def store_pattern(self, pattern_id: str, pattern_data: dict) -> None:
        """Store trading pattern"""
        self.patterns[pattern_id] = {
            "data": pattern_data,
            "timestamp": time.time(),
            "occurrences": self.patterns.get(pattern_id, {}).get("occurrences", 0) + 1
        }
    
    def get_pattern(self, pattern_id: str) -> Optional[dict]:
        """Retrieve stored pattern"""
        return self.patterns.get(pattern_id)
    
    def update_market_knowledge(self, key: str, value: Any) -> None:
        """Update market knowledge base"""
        self.market_knowledge[key] = {
            "value": value,
            "timestamp": time.time()
        }
    
    def get_market_knowledge(self, key: str) -> Optional[Any]:
        """Retrieve market knowledge"""
        entry = self.market_knowledge.get(key)
        return entry["value"] if entry else None


class ModelAgnosticEngram:
    """ENGRAM core that works with any AI model"""
    
    def __init__(self):
        self.router = ModelRouter()
        self.semantic_core = SemanticCore()
        self.pattern_memory = PatternMemory()
        self.available_funds = 1.0
    
    async def analyze_with_best_model(
        self,
        market_data: dict,
        task_type: TaskType = TaskType.REGIME_DETECTION
    ) -> AnalysisResult:
        """Route to best available model for this analysis"""
        
        start_time = time.time()
        
        # Select optimal model
        selected_model = self.router.select_optimal_model(
            task_type=task_type,
            budget=self.available_funds,
            max_latency=5000
        )
        
        if not selected_model:
            # Fallback to default analysis
            return self._fallback_analysis(market_data, task_type)
        
        # Execute analysis (simulated for now)
        result = await self._execute_model_analysis(selected_model, market_data, task_type)
        
        # Store in semantic core
        self.semantic_core.store_analysis(result)
        
        # Record performance
        latency = int((time.time() - start_time) * 1000)
        self.router.record_performance(
            selected_model.model_name,
            success=True,
            latency=latency,
            quality_score=result.confidence
        )
        
        return result
    
    async def _execute_model_analysis(
        self,
        model: ModelConfig,
        market_data: dict,
        task_type: TaskType
    ) -> AnalysisResult:
        """Execute analysis with selected model"""
        start_time = time.time()
        
        # Simulate model analysis
        # In production, this would call the actual model API
        result_data = {
            "regime": "bull",
            "confidence": 0.75,
            "indicators": {
                "trend": "upward",
                "momentum": "strong"
            }
        }
        
        latency = int((time.time() - start_time) * 1000)
        
        return AnalysisResult(
            task_type=task_type,
            result=result_data,
            confidence=0.75,
            model_used=model.model_name,
            latency_ms=latency,
            tokens_used=100
        )
    
    def _fallback_analysis(self, market_data: dict, task_type: TaskType) -> AnalysisResult:
        """Fallback when no model available"""
        return AnalysisResult(
            task_type=task_type,
            result={"status": "fallback", "action": "hold"},
            confidence=0.5,
            model_used="fallback",
            latency_ms=0,
            tokens_used=0
        )
    
    def upgrade_models(self, new_model: ModelConfig) -> bool:
        """Seamlessly upgrade to better models"""
        self.router.add_model(new_model)
        return True
    
    def get_status(self) -> dict:
        """Get intelligence system status"""
        return {
            "models_available": len(self.router.models),
            "patterns_stored": len(self.pattern_memory.patterns),
            "analyses_performed": len(self.semantic_core.analysis_history),
            "available_funds": self.available_funds
        }


class PatternMemory:
    """Pattern storage for trading patterns"""
    
    def __init__(self):
        self.patterns: Dict[str, dict] = {}
    
    def store(self, pattern_id: str, pattern_data: dict) -> None:
        self.patterns[pattern_id] = pattern_data
    
    def get(self, pattern_id: str) -> Optional[dict]:
        return self.patterns.get(pattern_id)

# Add analyze method to ModelAgnosticEngram class
# This is a monkey-patch approach for quick fix

_original_init = ModelAgnosticEngram.__init__

def _patched_init(self):
    _original_init(self)
    
async def analyze(self, task_type: TaskType, market_data: dict) -> AnalysisResult:
    """Wrapper for analyze_with_best_model with swapped argument order"""
    return await self.analyze_with_best_model(market_data, task_type)

ModelAgnosticEngram.analyze = analyze

# Add get_intelligence_stats as alias for get_status
ModelAgnosticEngram.get_intelligence_stats = ModelAgnosticEngram.get_status
