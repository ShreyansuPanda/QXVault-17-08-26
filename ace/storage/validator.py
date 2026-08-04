"""Validator for the Vault Storage Service.

Ensures that persisted data contains a complete ``EncryptedPayload`` and that
required metadata fields are present.
"""

from __future__ import annotations

from typing import Any

from .exceptions import StorageValidationError, DuplicateSecretError
from .models import StoredSecret
from ..crypto.constants import CryptoAlgorithm

__all__: list[str] = ["StorageValidator"]


class StorageValidator:
    """Stateless validator for ``StoredSecret`` instances.
    """

    @staticmethod
    def validate(secret: StoredSecret) -> None:
        """Raise ``StorageValidationError`` if any required field is missing or invalid.
        """
        if not secret.secret_id:
            raise StorageValidationError("Secret identifier must be provided.")
        if not secret.ciphertext:
            raise StorageValidationError("Ciphertext must be provided.")
        if not secret.nonce:
            raise StorageValidationError("Nonce must be provided.")
        if secret.algorithm != CryptoAlgorithm.AES_256_GCM:
            raise StorageValidationError(f"Unsupported algorithm: {secret.algorithm}")
        # Additional metadata checks can be added here.
        # No duplicate check here – handled by the service layer.
