"""Pipeline stage contract for ACE.

A stage must provide a single ``execute`` method that accepts an
:class:`ace.models.ExecutionContext` and returns an (potentially modified)
``ExecutionContext``.  The contract is expressed as a ``Protocol`` to avoid a
runtime inheritance requirement while still providing static type checking.
"""

from __future__ import annotations

from typing import Protocol

from ace.models import ExecutionContext

__all__: list[str] = ["PipelineStage"]


class PipelineStage(Protocol):
    """Protocol that all pipeline stages must implement."""

    def execute(self, context: ExecutionContext) -> ExecutionContext:
        """Process ``context`` and return the (possibly updated) context."""
        ...
