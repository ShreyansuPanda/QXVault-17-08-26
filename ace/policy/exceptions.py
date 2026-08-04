"""Policy subsystem specific exceptions.

Reuses the ACE core exception hierarchy.
"""

from __future__ import annotations

from ace.exceptions.base import ACEError

__all__: list[str] = ["PolicyError"]


class PolicyError(ACEError):
    """Base class for all policy‑engine related errors."""
