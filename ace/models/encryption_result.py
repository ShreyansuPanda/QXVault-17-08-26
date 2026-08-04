"""Model capturing the outcome of an encryption operation.

Purpose:
    Provides the ciphertext and auxiliary metadata produced by the crypto
    subsystem.
Owner:
    Encryption Engine
Created By:
    Crypto Service
Consumed By:
    Storage Engine, Audit Service, Decision Reporter
Lifecycle:
    Produced once encryption completes and retained for the request duration.
Example:
    >>> from ace.models import EncryptionResult
    >>> er = EncryptionResult(
    ...     ciphertext="base64encoded...",
    ...     algorithm="AES256_GCM",
    ...     key_version="v1",
    ...     integrity_metadata={"tag": "abc"},
    ...     encryption_metadata={"nonce": "xyz"},
    ... )
"""

from __future__ import annotations

from typing import Dict, Optional

from pydantic import BaseModel, ConfigDict, Field
from ace.constants.algorithms import SupportedAlgorithm

__all__: list[str] = ["EncryptionResult"]


class EncryptionResult(BaseModel):
    """Immutable container for encryption output data."""

    model_config = ConfigDict(frozen=True)

    ciphertext: bytes = Field(..., description="Raw ciphertext bytes produced by encryption")
    algorithm: SupportedAlgorithm = Field(..., description="Algorithm used for encryption")
    key_version: str = Field(..., description="Version identifier of the encryption key")
    integrity_metadata: Optional[Dict[str, str]] = Field(
        None, description="Metadata required for integrity verification"
    )
    encryption_metadata: Optional[Dict[str, str]] = Field(
        None, description="Additional metadata such as nonce or IV"
    )
