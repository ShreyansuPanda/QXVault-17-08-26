"""Validator for the Crypto subsystem.

Ensures cryptographic parameters conform to expectations using the
``CryptoAlgorithm`` enumeration.
"""

from __future__ import annotations

from .models import EncryptedPayload, KeyInfo
from .exceptions import CryptoError
from .constants import CryptoAlgorithm

__all__: list[str] = ["CryptoValidator"]


class CryptoValidator:
    """Stateless validator for encryption/decryption parameters."""

    @staticmethod
    def validate_key(key: KeyInfo) -> None:
        if len(key.key_bytes) != 32:
            raise CryptoError("Invalid key size; AES‑256 requires 32‑byte keys.")
        if key.algorithm != CryptoAlgorithm.AES_256_GCM:
            raise CryptoError(f"Unsupported algorithm: {key.algorithm}")

    @staticmethod
    def validate_payload(payload: EncryptedPayload) -> None:
        if len(payload.nonce) != 12:
            raise CryptoError("Invalid nonce size; AES‑GCM requires 12‑byte nonces.")
        if not payload.ciphertext:
            raise CryptoError("Ciphertext is empty.")
        if payload.algorithm != CryptoAlgorithm.AES_256_GCM:
            raise CryptoError(f"Unsupported algorithm: {payload.algorithm}")
