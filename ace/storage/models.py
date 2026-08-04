"""Immutable Pydantic models for the storage subsystem.

These models represent the data persisted in the SQLite database.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional, Dict, Any

from pydantic import BaseModel, ConfigDict, Field

from ace.crypto.constants import CryptoAlgorithm
from ace.crypto.models import EncryptedPayload

__all__: list[str] = [
    "StoredSecret",
    "StorageMetadata",
]


class StorageMetadata(BaseModel):
    """Metadata stored alongside the encrypted payload.

    Includes optional risk level, tags, and any additional JSON‑serialisable data.
    Also stores adaptive‑cryptography decision metadata for auditability.
    """

    model_config = ConfigDict(frozen=True)
    # Existing fields
    risk_level: Optional[str] = Field(None, description="Risk level derived from the RiskProfile")
    labels: Dict[str, Any] = Field(default_factory=dict, description="User‑defined key/value labels for the secret")
    additional: Dict[str, Any] = Field(default_factory=dict, description="Arbitrary additional metadata")
    # New adaptive‑cryptography metadata (all optional for backward compatibility)
    classification: Optional[str] = Field(None, description="Secret classification category")
    risk_score: Optional[float] = Field(None, description="Numerical risk score")
    crypto_profile: Optional[str] = Field(None, description="Name of selected CryptoExecutionProfile")
    execution_strategy: Optional[str] = Field(None, description="Execution strategy for the crypto profile")
    primary_algorithm: Optional[str] = Field(None, description="Primary algorithm used for encryption")
    secondary_algorithm: Optional[str] = Field(None, description="Secondary algorithm (if hybrid) used for encryption")
    hybrid: Optional[bool] = Field(None, description="Whether hybrid encryption (AES+ML‑KEM) was used")
    pq_key_id: Optional[str] = Field(None, description="Post‑quantum key identifier (if applicable)")
    rotation_days: Optional[int] = Field(None, description="Rotation interval in days for the secret")
    encrypted_at: Optional[datetime] = Field(None, description="Timestamp when encryption completed")
    encapsulated_key: Optional[str] = Field(None, description="ML-KEM encapsulated key (base64 encoded) for hybrid decryption")

    @property
    def encapsulated_key_bytes(self) -> Optional[bytes]:
        """Return encapsulated key as bytes, decoding from base64 if present."""
        if self.encapsulated_key is None:
            return None
        import base64
        return base64.b64decode(self.encapsulated_key)


class StoredSecret(BaseModel):
    """Representation of an encrypted secret persisted in the vault.
    """

    model_config = ConfigDict(frozen=True)
    secret_id: str = Field(..., description="Primary identifier for the secret")
    name: str = Field(..., description="Human‑readable name of the secret")
    ciphertext: bytes = Field(..., description="Encrypted payload bytes")
    nonce: bytes = Field(..., description="Nonce used for encryption")
    algorithm: str = Field(..., description="Algorithm identifier (e.g., 'AES-256-GCM')")
    metadata: StorageMetadata = Field(..., description="Associated metadata for the secret")
    created_at: datetime = Field(..., description="Timestamp when the secret was first stored")
    updated_at: datetime = Field(..., description="Timestamp of the most recent update")

    def to_encrypted_payload(self) -> EncryptedPayload:
        """Reconstruct an EncryptedPayload from stored data for decryption.

        This is the single canonical reconstruction method. All decryption
        workflows should use this method to ensure consistency.
        """
        meta = self.metadata

        # Canonical algorithm string - stored as canonical value "AES-256-GCM"
        algorithm_str = self.algorithm
        if algorithm_str == "AES256_GCM":
            algorithm_str = "AES-256-GCM"
        algorithm = CryptoAlgorithm(algorithm_str)

        # Prefer execution_strategy from metadata, fallback to additional
        execution_strategy = meta.execution_strategy
        if execution_strategy is None and meta.additional:
            execution_strategy = meta.additional.get("execution_strategy")

        return EncryptedPayload(
            ciphertext=self.ciphertext,
            nonce=self.nonce,
            algorithm=algorithm,
            hybrid=meta.hybrid,
            key_id=meta.pq_key_id,
            encapsulated_key=meta.encapsulated_key_bytes,
            execution_strategy=execution_strategy,
            secondary_algorithm=CryptoAlgorithm(meta.secondary_algorithm) if meta.secondary_algorithm else None,
        )
