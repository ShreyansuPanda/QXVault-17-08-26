"""Context Builder subsystem package.

Provides the orchestration component that constructs a complete ``ExecutionContext``
from a raw ``Secret`` and an ``Operation``.
"""

from .builder import ContextBuilder

__all__: list[str] = ["ContextBuilder"]
