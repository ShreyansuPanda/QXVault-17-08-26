"""Policy Engine pipeline stage.

Wraps the deterministic ``ace.policy.engine.PolicyEngine`` orchestrator and
conforms to the ``PipelineStage`` contract.
"""

from __future__ import annotations

from ace.models import ExecutionContext
from ace.interfaces.pipeline_stage import PipelineStage
from ace.policy.engine import PolicyEngine as CorePolicyEngine

__all__: list[str] = ["PolicyEngine"]


class PolicyEngine:
    """Pipeline stage that adds a ``SecurityPolicy`` to the context."""

    def __init__(self) -> None:
        self._engine = CorePolicyEngine()

    def execute(self, context: ExecutionContext) -> ExecutionContext:
        """Delegate to the core policy engine and return enriched context."""
        return self._engine.execute(context)
