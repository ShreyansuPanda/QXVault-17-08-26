"""Lightweight pipeline abstraction for ACE.

The pipeline consists of an ordered collection of *stages*.
Each stage receives an :class:`ace.models.ExecutionContext` and must return an
updated ``ExecutionContext``.  No stage is aware of the purpose of the others –
the pipeline merely wires them together.

All stages are implemented as simple callables (objects with ``__call__``) to
avoid a heavyweight inheritance hierarchy.  Placeholder stages for the early
sprints simply return the context unchanged.
"""

from __future__ import annotations

from typing import List, Callable
from ace.interfaces.pipeline_stage import PipelineStage

from ace.models import ExecutionContext

__all__: list[str] = ["Pipeline"]


class Pipeline:
    """Execute a series of stages on an ``ExecutionContext``.

    The pipeline is intentionally simple: stages are called sequentially.  If a
    stage raises an exception the pipeline aborts and propagates the error –
    higher‑level orchestration decides how to handle failures.
    """

    def __init__(self, stages: List[PipelineStage]) -> None:
        self._stages: List[Callable[[ExecutionContext], ExecutionContext]] = stages

    def execute(self, context: ExecutionContext) -> ExecutionContext:
        """Run all registered stages on ``context``.

        Returns the final ``ExecutionContext`` produced by the last stage.
        """

        for stage in self._stages:
            context = stage.execute(context)
        return context


from ace.stages.context_builder import ContextBuilder
from ace.stages.secret_classifier import SecretClassifierStage
from ace.stages.risk_analyzer import RiskAnalyzer
from ace.stages.policy_engine import PolicyEngine
from ace.stages.crypto_selector_stage import CryptoSelectorStage
from ace.stages.crypto_engine import CryptoEngine
from ace.stages.decision_builder import DecisionBuilder
