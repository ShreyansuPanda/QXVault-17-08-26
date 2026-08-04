"""Placeholder CryptoSelector stage.

No‑op implementation that returns the context unchanged.
"""

from __future__ import annotations

from ace.models import ExecutionContext
from ace.interfaces.pipeline_stage import PipelineStage

__all__: list[str] = ["CryptoSelector"]


class CryptoSelector:
    """No‑op Crypto Selector stage."""

    def execute(self, ctx: ExecutionContext) -> ExecutionContext:  # noqa: D401
        return ctx
