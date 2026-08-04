"""Encryptor component – performs AES‑256‑GCM encryption.

Stateless encryptor that encrypts plaintext with a given ``KeyInfo`` and returns an
``EncryptedPayload``. It obtains the nonce exclusively from ``NonceManager`` and
uses the strongly‑typed ``CryptoAlgorithm`` enum.
"""

from __future__ import annotations

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from .models import EncryptedPayload, KeyInfo
from .validator import CryptoValidator
from .nonce_manager import NonceManager
from .constants import CryptoAlgorithm

__all__: list[str] = ["Encryptor"]


class Encryptor:
    """Stateless encryptor for AES‑256‑GCM."""

    @staticmethod
    def encrypt(plaintext: str, key: KeyInfo) -> EncryptedPayload:
        """Encrypt ``plaintext`` with ``key`` and return an ``EncryptedPayload``.
        """
        CryptoValidator.validate_key(key)
        aesgcm = AESGCM(key.key_bytes)
        nonce = NonceManager.generate()
        ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), associated_data=None)
        payload = EncryptedPayload(
            ciphertext=ciphertext,
            nonce=nonce,
            algorithm=CryptoAlgorithm.AES_256_GCM,
        )
        CryptoValidator.validate_payload(payload)
        return payload
