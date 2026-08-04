"""ACEGateway – orchestrates execution of the ACE pipeline.

The gateway owns a :class:`ace.pipeline.Pipeline` instance that contains the
ordered placeholder stages.  It receives an :class:`ace.models.ExecutionContext`
from the engine, forwards it to the pipeline, and returns the final context.

No business logic is performed here; the gateway is a thin wrapper that ties the
pipeline to the engine.
"""

from __future__ import annotations

from ace.pipeline import Pipeline
from ace.stages.context_builder import ContextBuilder
from ace.stages.risk_analyzer import RiskAnalyzer
from ace.stages.secret_classifier import SecretClassifierStage
from ace.stages.policy_engine import PolicyEngine
from ace.stages.crypto_selector_stage import CryptoSelectorStage
from ace.stages.crypto_engine import CryptoEngine
from ace.stages.decision_builder import DecisionBuilder
from ace.models import ExecutionContext

__all__: list[str] = ["ACEGateway"]


class ACEGateway:
    """Core orchestration component for ACE.

    Responsibilities:
    * Hold a ``Pipeline`` instance.
    * Expose an ``execute`` method that runs the pipeline on a provided
      ``ExecutionContext``.
    The gateway is deliberately agnostic of what each stage does – it merely
    passes the context through.
    """

    def __init__(self) -> None:
        # Register placeholder stages in the required order.
        stages = [
            ContextBuilder(),
            SecretClassifierStage(),
            RiskAnalyzer(),
            PolicyEngine(),
            CryptoSelectorStage(),
            CryptoEngine(),
            DecisionBuilder(),
        ]
        self._pipeline = Pipeline(stages)

    def execute(self, context: ExecutionContext) -> ExecutionContext:
        """Execute the pipeline on ``context`` and return the final context."""

        return self._pipeline.execute(context)
