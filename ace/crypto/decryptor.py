"""Decryptor component – performs AES‑256‑GCM decryption.

Stateless component that takes an :class:`EncryptedPayload` and a
:class:`KeyInfo` and returns the original plaintext.
"""

from __future__ import annotations

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from .models import EncryptedPayload, DecryptionResult, KeyInfo
from .validator import CryptoValidator
from .exceptions import CryptoError

__all__: list[str] = ["Decryptor"]


class Decryptor:
    """Stateless AES‑256‑GCM decryption.
    """

    @staticmethod
    def decrypt(payload: EncryptedPayload, key: KeyInfo) -> DecryptionResult:
        """Decrypt ``payload`` with ``key`` and return a ``DecryptionResult``.
        """
        CryptoValidator.validate_key(key)
        CryptoValidator.validate_payload(payload)
        aesgcm = AESGCM(key.key_bytes)
        try:
            plaintext_bytes = aesgcm.decrypt(payload.nonce, payload.ciphertext, associated_data=None)
            verified = True
        except Exception:
            raise CryptoError("Decryption failed or authentication tag mismatch.")
        return DecryptionResult(plaintext=plaintext_bytes.decode(), verified=verified)
