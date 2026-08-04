"""Crypto subsystem specific exceptions.

All crypto errors inherit from the core ACE error hierarchy.
"""

from __future__ import annotations

from ace.exceptions.base import ACEError

__all__: list[str] = ["CryptoError"]


class CryptoError(ACEError):
    """Base class for all crypto‑engine related errors."""
