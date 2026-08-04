"""Repository layer for the storage subsystem.

Provides a thin persistence wrapper that forwards all operations to the
underlying ``StorageProvider`` implementation. No business logic, validation,
encryption, or ID generation is performed here.
"""

from __future__ import annotations

from typing import List

from .provider import StorageProvider
from .models import StoredSecret

__all__: list[str] = ["StorageRepository"]


class StorageRepository:
    """Thin wrapper around a ``StorageProvider``.

    The repository solely forwards CRUD calls to the provider. It does not
    perform any validation, encryption, timestamp handling, or duplicate checks.
    """

    def __init__(self, provider: StorageProvider) -> None:
        self._provider = provider

    def insert(self, secret: StoredSecret) -> None:
        self._provider.insert(secret)

    def fetch(self, secret_id: str) -> StoredSecret:
        return self._provider.fetch(secret_id)

    def update(self, secret: StoredSecret) -> None:
        self._provider.update(secret)

    def delete(self, secret_id: str) -> None:
        self._provider.delete(secret_id)

    def list(self) -> List[StoredSecret]:
        print("[REPO] 1 list entering")
        result = self._provider.list()
        print("[REPO] 2 list returned {} items".format(len(result)))
        return result

    def exists(self, secret_id: str) -> bool:
        return self._provider.exists(secret_id)
