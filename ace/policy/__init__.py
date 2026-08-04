"""Policy Decision Engine package.

Provides deterministic translation from a ``RiskProfile`` to an immutable
``SecurityPolicy``.
"""

from .engine import PolicyEngine

__all__: list[str] = ["PolicyEngine"]
