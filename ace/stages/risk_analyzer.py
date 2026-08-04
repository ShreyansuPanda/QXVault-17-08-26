"""Risk Analyzer pipeline stage.

Wraps ``ace.risk.analyzer.RiskAnalyzer`` to conform to the ``PipelineStage``
contract (exposes ``execute``). This stage enriches the ``ExecutionContext``
with a deterministic ``RiskProfile``.
"""

from __future__ import annotations

from ace.models import ExecutionContext
from ace.interfaces.pipeline_stage import PipelineStage
from ace.risk.analyzer import RiskAnalyzer as RiskEngine

__all__: list[str] = ["RiskAnalyzer"]


class RiskAnalyzer:
    """Pipeline stage that adds a ``RiskProfile`` to the context."""

    def __init__(self) -> None:
        self._engine = RiskEngine()

    def execute(self, context: ExecutionContext) -> ExecutionContext:
        """Run risk analysis and return the enriched context."""
        return self._engine.execute(context)
