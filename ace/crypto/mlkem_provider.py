"""ML‑KEM provider – thin wrapper around liboqs (ML‑KEM‑768).

The provider isolates post‑quantum key‑encapsulation functionality from the rest
of the cryptographic subsystem.  It does **not** perform any symmetric encryption,
does not interact with the CryptoEngine, storage, or any other component – it
solely creates a key pair, encapsulates a shared secret, and decapsulates it.

All liboqs exceptions are captured and re‑raised as :class:`ace.crypto.exceptions.CryptoError`
so that callers see a uniform error type.
"""

from __future__ import annotations

from typing import Tuple

import oqs  # liboqs‑python provides the ML‑KEM implementation.

from .exceptions import CryptoError

__all__: list[str] = ["MLKEMProvider"]


class MLKEMProvider:
    """Utility class for ML‑KEM‑768 key‑encapsulation.

    The public API mirrors the essential KEM operations:

    * :meth:`generate_keypair` – returns a tuple ``(public_key, secret_key)``.
    * :meth:`encapsulate` – given a ``public_key`` returns ``(ciphertext,
      shared_secret)``.
    * :meth:`decapsulate` – given ``ciphertext`` and the matching ``secret_key``
      returns the ``shared_secret``.
    """

    _ALG_NAME = "ML-KEM-768"

    @staticmethod
    def generate_keypair() -> Tuple[bytes, bytes]:
        """Generate an ML‑KEM‑768 public/secret key pair.

        Returns
        -------
        Tuple[bytes, bytes]
            ``(public_key, secret_key)`` – both as raw ``bytes`` objects.
        """
        try:
            with oqs.KeyEncapsulation(MLKEMProvider._ALG_NAME) as kem:
                public_key = kem.generate_keypair()
                secret_key = kem.export_secret_key()
                return public_key, secret_key
        except Exception as exc:
            raise CryptoError(f"ML‑KEM key generation failed: {exc}") from exc

    @staticmethod
    def encapsulate(public_key: bytes) -> Tuple[bytes, bytes]:
        """Encapsulate a shared secret for the given ``public_key``.

        Parameters
        ----------
        public_key: bytes
            The recipient's public key (as produced by :meth:`generate_keypair`).

        Returns
        -------
        Tuple[bytes, bytes]
            ``(ciphertext, shared_secret)`` where ``ciphertext`` can be sent to the
            recipient and ``shared_secret`` is the derived secret.
        """
        try:
            with oqs.KeyEncapsulation(MLKEMProvider._ALG_NAME) as kem:
                ciphertext, shared_secret = kem.encap_secret(public_key)
                return ciphertext, shared_secret
        except Exception as exc:
            raise CryptoError(f"ML‑KEM encapsulation failed: {exc}") from exc

    @staticmethod
    def decapsulate(ciphertext: bytes, secret_key: bytes) -> bytes:
        """Decapsulate ``ciphertext`` using the holder's ``secret_key``.

        Parameters
        ----------
        ciphertext: bytes
            The encapsulated ciphertext received from the sender.
        secret_key: bytes
            The secret key belonging to the public key used during encapsulation.

        Returns
        -------
        bytes
            The recovered shared secret.
        """
        try:
            # Re‑construct the KEM instance using the provided secret key.
            with oqs.KeyEncapsulation(MLKEMProvider._ALG_NAME, secret_key=secret_key) as kem:
                shared_secret = kem.decap_secret(ciphertext)
                return shared_secret
        except Exception as exc:
            raise CryptoError(f"ML‑KEM decapsulation failed: {exc}") from exc
