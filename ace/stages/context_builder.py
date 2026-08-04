"""Placeholder ContextBuilder stage.

It complies with the ``PipelineStage`` protocol and returns the context
unchanged.  Real logic will be added in a later sprint.
"""

from __future__ import annotations

from ace.models import ExecutionContext
from ace.interfaces.pipeline_stage import PipelineStage

__all__: list[str] = ["ContextBuilder"]


class ContextBuilder:
    """No‑op implementation of the Context Builder stage."""

    def execute(self, ctx: ExecutionContext) -> ExecutionContext:  # noqa: D401
        return ctx
