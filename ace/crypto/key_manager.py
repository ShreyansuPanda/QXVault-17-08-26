"""Key manager for the Crypto subsystem.

Manages in‑memory symmetric keys for demonstration purposes.
"""

from __future__ import annotations

import os
import uuid
from typing import Dict

from .models import KeyInfo
from .exceptions import CryptoError

__all__: list[str] = ["KeyManager"]


class KeyManager:
    # Shared cache across all instances to ensure consistent key retrieval.
    _global_keys: Dict[str, KeyInfo] = {}
    """Simple in‑memory key manager.

    Keys are generated on demand and cached for the lifetime of the process.
    """

    def __init__(self) -> None:
        # Instance cache (kept for backward compatibility) – also populate shared class cache.
        self._keys: Dict[str, KeyInfo] = {}

    def get_key(self, secret_identifier: str) -> KeyInfo:
        """Return the existing key for ``secret_identifier`` or generate a new one.
        """
        # First check shared global cache.
        if secret_identifier in self.__class__._global_keys:
            # Populate instance cache for faster future access.
            self._keys[secret_identifier] = self.__class__._global_keys[secret_identifier]
            return self.__class__._global_keys[secret_identifier]
        # Check instance cache.
        if secret_identifier in self._keys:
            return self._keys[secret_identifier]
        # Generate a new 256‑bit key for AES‑GCM.
        key_bytes = os.urandom(32)
        key_id = str(uuid.uuid4())
        key_info = KeyInfo(key_id=key_id, key_bytes=key_bytes)
        # Store in both caches.
        self._keys[secret_identifier] = key_info
        self.__class__._global_keys[secret_identifier] = key_info
        return key_info
