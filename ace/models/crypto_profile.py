"""Model describing cryptographic configuration for a request.

Purpose:
    Encapsulates the algorithmic parameters selected for encryption.
Owner:
    Crypto Engine
Created By:
    Crypto Configuration Service
Consumed By:
    Encryption Engine, Audit Service
Lifecycle:
    Generated after decision making and immutable thereafter.
Example:
    >>> from ace.models import CryptoProfile
    >>> cp = CryptoProfile(
    ...     algorithm="AES256_GCM",
    ...     mode="GCM",
    ...     key_size=256,
    ...     hybrid_enabled=False,
    ...     pqc_enabled=False,
    ...     integrity_mode="AES-GCM",
    ... )
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field
from ace.constants.algorithms import SupportedAlgorithm

__all__: list[str] = ["CryptoProfile"]


class CryptoProfile(BaseModel):
    """Immutable description of cryptographic settings for a request."""

    model_config = ConfigDict(frozen=True)

    algorithm: SupportedAlgorithm = Field(..., description="Algorithm identifier")
    mode: str = Field(..., description="Operation mode, e.g., GCM, CBC")
    key_size: int = Field(..., description="Key size in bits")
    hybrid_enabled: bool = Field(..., description="Whether hybrid encryption is used")
    pqc_enabled: bool = Field(..., description="Whether post‑quantum crypto is enabled")
    integrity_mode: str = Field(..., description="Integrity protection mode")
