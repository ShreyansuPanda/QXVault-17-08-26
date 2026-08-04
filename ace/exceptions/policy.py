"""Exceptions raised during policy evaluation.

The hierarchy mirrors the rest of the ACE error model.
"""

from __future__ import annotations

from .base import ACEError

__all__: list[str] = ["PolicyError"]


class PolicyError(ACEError):
    """Indicates a violation or misconfiguration of a security policy.

    Examples include a requested algorithm that is disallowed by the active
    policy or missing mandatory policy attributes.
    """
