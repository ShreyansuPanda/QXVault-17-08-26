"""Crypto Engine pipeline stage.

Wraps the ``ace.crypto.engine.CryptoEngine`` orchestrator and conforms to the
``PipelineStage`` contract (exposes ``execute``).
"""

from __future__ import annotations

from ace.models import ExecutionContext
from ace.interfaces.pipeline_stage import PipelineStage
from ace.crypto.engine import CryptoEngine as CoreCryptoEngine

__all__: list[str] = ["CryptoEngine"]


class CryptoEngine:
    """Pipeline stage that performs encryption/decryption according to policy."""

    def __init__(self) -> None:
        self._engine = CoreCryptoEngine()

    def execute(self, context: ExecutionContext) -> ExecutionContext:
        """Delegate to the core crypto engine and return enriched context."""
        return self._engine.execute(context)
