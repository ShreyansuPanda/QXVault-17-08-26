"""Crypto algorithm enumeration.

Provides a strongly typed identifier for supported algorithms.
"""

from __future__ import annotations

from enum import Enum

class CryptoAlgorithm(str, Enum):
    """Supported cryptographic algorithms."""

    AES_256_GCM = "AES-256-GCM"
    AES256_GCM = "AES-256-GCM"
    KYBER1024 = "KYBER1024"
    # Future algorithms can be added here, e.g.,
    # CHACHA20_POLY1305 = "ChaCha20-Poly1305"

# Backward‑compatible alias expected by existing code/tests
SupportedAlgorithm = CryptoAlgorithm
