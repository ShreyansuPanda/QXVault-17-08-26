"""Persistent PQ (ML‑KEM) key manager.

The vault maintains a **single** ML‑KEM‑768 key pair in memory for the lifetime of the
process. The pair is generated lazily on first request and then reused for all
hybrid encryptions/decryptions.  No persistence to disk, rotation, or external
storage is performed – this satisfies the current requirement for an in‑memory
vault‑wide key.

Public API
==========
- ``get_public_key()`` – returns the public key (bytes).
- ``get_private_key(key_id)`` – returns the matching private key (bytes). The
  ``key_id`` argument is accepted for future extensibility; the current
  implementation only supports the constant ``"pq-master-key"``.
- ``get_key_id()`` – returns the identifier string used in the payload.
"""

from __future__ import annotations

from typing import Tuple

from .mlkem_provider import MLKEMProvider
from .exceptions import CryptoError

__all__: list[str] = ["PQKeyManager"]


class PQKeyManager:
    """In‑memory holder of a single ML‑KEM‑768 key pair.

    The manager is deliberately simple – it creates the key pair on first use
    and then returns the existing values for subsequent calls.
    """

    _public_key: bytes | None = None
    _private_key: bytes | None = None
    _key_id: str = "pq-master-key"

    @classmethod
    def _ensure_keypair(cls) -> None:
        """Generate the key pair if it does not yet exist.

        This private helper is called by the public getters.
        """
        if cls._public_key is None or cls._private_key is None:
            try:
                public_key, private_key = MLKEMProvider.generate_keypair()
            except Exception as exc:
                raise CryptoError(f"Failed to generate PQ key pair: {exc}") from exc
            cls._public_key = public_key
            cls._private_key = private_key

    @classmethod
    def get_public_key(cls) -> bytes:
        """Return the persistent ML‑KEM public key, generating it if needed."""
        cls._ensure_keypair()
        return cls._public_key  # type: ignore[return-value]

    @classmethod
    def get_private_key(cls, key_id: str) -> bytes:
        """Return the private key for *key_id*.

        The implementation only knows a single key identifier (``pq-master-key``).
        If a different identifier is supplied a ``CryptoError`` is raised.
        """
        if key_id != cls._key_id:
            raise CryptoError(f"Unknown PQ key identifier: {key_id}")
        cls._ensure_keypair()
        return cls._private_key  # type: ignore[return-value]

    @classmethod
    def get_key_id(cls) -> str:
        """Return the identifier used for the stored key pair."""
        return cls._key_id
