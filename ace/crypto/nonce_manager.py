"""Nonce manager for the Crypto subsystem.

Generates cryptographically secure nonces for AES‑GCM.
"""

from __future__ import annotations

import os

__all__: list[str] = ["NonceManager"]


class NonceManager:
    """Generates a fresh 96‑bit nonce for each encryption operation."""

    @staticmethod
    def generate() -> bytes:
        """Return a 12‑byte nonce suitable for AES‑GCM.
        """
        return os.urandom(12)
