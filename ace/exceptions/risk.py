"""Exceptions related to risk assessment.

These are raised when the risk engine cannot produce a valid risk profile.
"""

from __future__ import annotations

from .base import ACEError

__all__: list[str] = ["RiskError"]


class RiskError(ACEError):
    """Raised when risk analysis encounters invalid or insufficient data.
    """
