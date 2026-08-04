"""Placeholder stage implementations for ACE pipeline.

Each stage implements the :class:`ace.interfaces.pipeline_stage.PipelineStage`
contract and simply returns the received ``ExecutionContext`` unchanged.
"""

from .context_builder import ContextBuilder
from .secret_classifier import SecretClassifierStage
from .risk_analyzer import RiskAnalyzer
from .policy_engine import PolicyEngine
from .crypto_selector_stage import CryptoSelectorStage
from .crypto_engine import CryptoEngine
from .decision_builder import DecisionBuilder

__all__: list[str] = [
    "ContextBuilder",
    "SecretClassifierStage",
    "RiskAnalyzer",
    "PolicyEngine",
    "CryptoSelectorStage",
    "CryptoEngine",
    "DecisionBuilder",
]
