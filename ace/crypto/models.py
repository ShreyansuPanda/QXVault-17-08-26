"""Immutable models for the Crypto subsystem.

All models are frozen Pydantic classes and use the ``CryptoAlgorithm`` enum for
algorithm identifiers.
"""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from .constants import CryptoAlgorithm

__all__: list[str] = [
    "EncryptedPayload",
    "EncryptionMetadata",
    "DecryptionResult",
    "KeyInfo",
]


class EncryptedPayload(BaseModel):
    """Result of an encryption operation.

    Contains the ciphertext and the nonce/IV used for AES‑GCM.
    """

    model_config = ConfigDict(frozen=True)
    ciphertext: bytes = Field(..., description="Ciphertext including authentication tag")
    nonce: bytes = Field(..., description="Nonce/IV used for encryption")
    algorithm: CryptoAlgorithm = Field(
        CryptoAlgorithm.AES_256_GCM,
        description="Algorithm identifier (for future use)",
    )
    # Hybrid‑encryption specific optional fields
    hybrid: Optional[bool] = False
    secondary_algorithm: Optional[CryptoAlgorithm] = None
    encapsulated_key: Optional[bytes] = None
    execution_strategy: Optional[str] = None
    key_id: Optional[str] = None


class EncryptionMetadata(BaseModel):
    """Additional metadata associated with an encryption.
    """

    model_config = ConfigDict(frozen=True)
    key_id: str = Field(..., description="Identifier of the key used")
    timestamp: int = Field(..., description="Unix timestamp when encryption occurred")


class DecryptionResult(BaseModel):
    """Result of a decryption operation.
    """

    model_config = ConfigDict(frozen=True)
    plaintext: str = Field(..., description="Decrypted secret value")
    verified: bool = Field(..., description="Whether authentication tag verification succeeded")


class KeyInfo(BaseModel):
    """Information about a cryptographic key.
    """

    model_config = ConfigDict(frozen=True)
    key_id: str = Field(..., description="Unique identifier for the key")
    key_bytes: bytes = Field(..., description="Raw key material")
    algorithm: CryptoAlgorithm = Field(
        CryptoAlgorithm.AES_256_GCM,
        description="Algorithm associated with the key",
    )
