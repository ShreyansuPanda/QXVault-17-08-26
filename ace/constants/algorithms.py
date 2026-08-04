"""Supported cryptographic algorithm identifiers.

Only identifiers are stored – actual implementations are provided by future
subsystems.  ``Enum`` is used to guarantee immutability and type‑safety.
"""

from __future__ import annotations

from enum import Enum

__all__: list[str] = ["SupportedAlgorithm"]


class SupportedAlgorithm(str, Enum):
    """Enumeration of algorithm names currently recognized by ACE.

    Future algorithms can be added by extending this Enum; the values are
    stable strings to facilitate configuration via environment variables.
    """

    AES256_GCM = "AES256_GCM"
    CHACHA20_POLY1305 = "CHACHA20_POLY1305"
    RSA_OAEP = "RSA_OAEP"
    ECDSA_SECP256R1 = "ECDSA_SECP256R1"
    # Placeholder for post‑quantum candidates – not yet implemented.
    KYBER1024 = "KYBER1024"
