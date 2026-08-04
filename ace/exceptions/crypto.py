"""Exceptions pertaining to cryptographic operations.

Subclasses inherit the full metadata contract from :class:`ACEError`.
"""

from __future__ import annotations

from .base import ACEError

__all__: list[str] = ["CryptoError"]


class CryptoError(ACEError):
    """Raised when a low‑level cryptographic primitive fails.

    This does **not** include policy‑level validation – those errors belong to
    :class:`PolicyError`.
    """
