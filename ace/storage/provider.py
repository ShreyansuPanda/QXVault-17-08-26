"""Abstract storage provider interface.

Implementations must provide basic CRUD operations using parameterised SQL.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Tuple, Any, Dict

from .models import StoredSecret

__all__: list[str] = ["StorageProvider"]


class StorageProvider(ABC):
    """Interface for storage back‑ends.

    All methods operate on immutable ``StoredSecret`` models.
    """

    @abstractmethod
    def insert(self, secret: StoredSecret) -> None:
        """Insert a new secret record."""

    @abstractmethod
    def fetch(self, secret_id: str) -> StoredSecret:
        """Retrieve a secret by its identifier."""

    @abstractmethod
    def update(self, secret: StoredSecret) -> None:
        """Update an existing secret record."""

    @abstractmethod
    def delete(self, secret_id: str) -> None:
        """Delete a secret by its identifier."""

    @abstractmethod
    def list(self) -> List[StoredSecret]:
        """Return all stored secrets."""

    @abstractmethod
    def exists(self, secret_id: str) -> bool:
        """Return True if a secret with ``secret_id`` exists."""
