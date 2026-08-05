"""PostgreSQL implementation of the StorageProvider interface.

Uses SQLAlchemy ORM for all database operations.
"""

from __future__ import annotations

from typing import List

from sqlalchemy import select, delete, exists
from sqlalchemy.sql import Select

from .provider import StorageProvider
from .models import StoredSecret
from .database import get_session
from .orm_models import SecretORM
from .converters import to_orm, from_orm, update_orm


class PostgresProvider(StorageProvider):
    """PostgreSQL storage provider using SQLAlchemy ORM.

    All operations use the get_session() context manager which handles
    commit, rollback, and session cleanup automatically.
    """

    def insert(self, secret: StoredSecret) -> None:
        """Insert a new secret record.

        Args:
            secret: The secret to insert.

        Raises:
            IntegrityError: If secret_id already exists (handled by StorageEngine).
        """
        with get_session() as session:
            orm = to_orm(secret)
            session.add(orm)

    def fetch(self, secret_id: str) -> StoredSecret:
        """Retrieve a secret by its identifier.

        Args:
            secret_id: The unique identifier of the secret.

        Returns:
            The StoredSecret model.

        Raises:
            KeyError: If secret does not exist.
        """
        with get_session() as session:
            stmt: Select = select(SecretORM).where(SecretORM.secret_id == secret_id)
            orm = session.execute(stmt).scalar_one_or_none()
            if orm is None:
                raise KeyError(f"Secret {secret_id} not found")
            return from_orm(orm)

    def update(self, secret: StoredSecret) -> None:
        """Update an existing secret record.

        Updates all fields except created_at.
        updated_at is updated to the new value from the secret model.

        Args:
            secret: The secret with updated values.

        Raises:
            KeyError: If secret does not exist.
        """
        with get_session() as session:
            stmt: Select = select(SecretORM).where(SecretORM.secret_id == secret.secret_id)
            orm = session.execute(stmt).scalar_one_or_none()
            if orm is None:
                raise KeyError(f"Secret {secret.secret_id} not found")

            update_orm(orm, secret)

    def delete(self, secret_id: str) -> None:
        """Delete a secret by its identifier.

        Args:
            secret_id: The unique identifier of the secret to delete.

        Note: Does not raise if secret does not exist (matches SQLiteProvider behavior).
              Captures rowcount for future logging/observability.
        """
        with get_session() as session:
            stmt = delete(SecretORM).where(SecretORM.secret_id == secret_id)
            result = session.execute(stmt)
            _ = result.rowcount  # captured for future logging

    def list(self) -> List[StoredSecret]:
        """Return all stored secrets ordered by created_at descending.

        Returns:
            List of StoredSecret models.
        """
        with get_session() as session:
            stmt: Select = select(SecretORM).order_by(SecretORM.created_at.desc())
            orms = session.execute(stmt).scalars().all()
            return [from_orm(orm) for orm in orms]

    def exists(self, secret_id: str) -> bool:
        """Return True if a secret with secret_id exists.

        Uses an efficient SQLAlchemy EXISTS query.

        Args:
            secret_id: The unique identifier to check.

        Returns:
            True if secret exists, False otherwise.
        """
        with get_session() as session:
            stmt = select(exists().where(SecretORM.secret_id == secret_id))
            return session.execute(stmt).scalar()

    # Extension points for future bulk operations (not implemented)
    # def bulk_insert(self, secrets: List[StoredSecret]) -> None: ...
    # def bulk_update(self, secrets: List[StoredSecret]) -> None: ...
    # def bulk_delete(self, secret_ids: List[str]) -> None: ...