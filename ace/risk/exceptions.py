"""Risk subsystem specific exceptions.

All exceptions inherit from the core ACE exception hierarchy.
"""

from __future__ import annotations

from ace.exceptions.base import ACEError

__all__: list[str] = ["RiskError"]


class RiskError(ACEError):
    """Base class for all risk‑engine related errors."""
