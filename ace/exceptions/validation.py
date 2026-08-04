"""Exceptions raised during configuration or input validation.

All validation errors ultimately inherit from :class:`ACEError`.
"""

from __future__ import annotations

from .base import ACEError

__all__: list[str] = ["ValidationError"]


class ValidationError(ACEError):
    """Raised when user‑provided data fails Pydantic or custom validation.
    """
