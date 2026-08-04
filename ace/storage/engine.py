"""StorageEngine – orchestrates validation and persistence.

It coordinates the ``StorageValidator`` and ``StorageRepository``.
"""

from __future__ import annotations

from .validator import StorageValidator
from .repository import StorageRepository
from .models import StoredSecret
from .exceptions import DuplicateSecretError, SecretNotFoundError

__all__: list[str] = ["StorageEngine"]


class StorageEngine:
    """Thin orchestrator for the storage subsystem.
    """

    def __init__(self, repository: StorageRepository) -> None:
        self._repo = repository
        self._validator = StorageValidator()

    def save(self, secret: StoredSecret) -> None:
        """Validate and insert a new secret.

        Raises ``DuplicateSecretError`` if the identifier already exists.
        """
        if self._repo.exists(secret.secret_id):
            raise DuplicateSecretError(f"Secret with id {secret.secret_id} already exists.")
        self._validator.validate(secret)
        self._repo.insert(secret)

    def retrieve(self, secret_id: str) -> StoredSecret:
        """Fetch a secret by identifier.

        Raises ``SecretNotFoundError`` if not present.
        """
        try:
            return self._repo.fetch(secret_id)
        except KeyError as exc:
            raise SecretNotFoundError(str(exc)) from exc

    def update(self, secret: StoredSecret) -> None:
        """Validate and update an existing secret.

        Raises ``SecretNotFoundError`` if the secret does not exist.
        """
        if not self._repo.exists(secret.secret_id):
            raise SecretNotFoundError(f"Secret {secret.secret_id} not found for update.")
        self._validator.validate(secret)
        self._repo.update(secret)

    def delete(self, secret_id: str) -> None:
        """Delete a secret.

        Raises ``SecretNotFoundError`` if the secret does not exist.
        """
        if not self._repo.exists(secret_id):
            raise SecretNotFoundError(f"Secret {secret_id} not found for deletion.")
        self._repo.delete(secret_id)

    def list(self) -> list[StoredSecret]:
        print("[STORAGE_ENGINE] 1 list entering")
        result = self._repo.list()
        print("[STORAGE_ENGINE] 2 list returning {} items".format(len(result)))
        return result

    def exists(self, secret_id: str) -> bool:
        """Check if a secret identifier exists in storage."""
        return self._repo.exists(secret_id)
