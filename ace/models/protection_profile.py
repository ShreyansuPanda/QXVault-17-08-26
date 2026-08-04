"""Protection profile model.

A lightweight immutable container that tells the Crypto Engine *what* to execute.
Only algorithm identifiers and high‑level flags are stored – no business logic.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ProtectionProfile:
    """Transport object describing the cryptographic configuration.

    * ``profile_name`` – human readable identifier for the profile.
    * ``symmetric_algorithm`` – name of the symmetric algorithm (e.g. ``AES_256_GCM``).
    * ``kem_algorithm`` – name of a KEM algorithm if used (``None`` for Sprint 1).
    * ``signature_algorithm`` – name of a signature scheme if used (``None`` for Sprint 1).
    * ``hybrid`` – flag indicating whether a hybrid scheme is required.
    * ``risk_level`` – the risk level (from ``RiskLevel``) that influenced the choice.
    * ``rotation_days`` – recommended key rotation interval.
    """

    profile_name: str
    symmetric_algorithm: str
    kem_algorithm: Optional[str] = None
    signature_algorithm: Optional[str] = None
    hybrid: bool = False
    risk_level: str = "low"
    rotation_days: Optional[int] = None
