"""Converters between Pydantic models and SQLAlchemy ORM models.

Pure conversion functions with no database access, repository logic,
provider logic, or business logic.
"""

from __future__ import annotations

from typing import Any, Dict

from .models import StoredSecret, StorageMetadata
from .orm_models import SecretORM


def storage_metadata_to_dict(metadata: StorageMetadata) -> Dict[str, Any]:
    """Convert StorageMetadata Pydantic model to dictionary for ORM."""
    return metadata.model_dump()


def dict_to_storage_metadata(data: Dict[str, Any]) -> StorageMetadata:
    """Convert dictionary to StorageMetadata Pydantic model."""
    return StorageMetadata(**data)


def to_orm(secret: StoredSecret) -> SecretORM:
    """Convert StoredSecret Pydantic model to SecretORM SQLAlchemy model.

    Args:
        secret: The Pydantic model to convert.

    Returns:
        A new SecretORM instance (not yet added to any session).
    """
    return SecretORM(
        secret_id=secret.secret_id,
        name=secret.name,
        ciphertext=secret.ciphertext,
        nonce=secret.nonce,
        algorithm=secret.algorithm,
        secret_metadata=storage_metadata_to_dict(secret.metadata),
        created_at=secret.created_at,
        updated_at=secret.updated_at,
    )


def from_orm(orm: SecretORM) -> StoredSecret:
    """Convert SecretORM SQLAlchemy model to StoredSecret Pydantic model.

    Args:
        orm: The ORM model to convert.

    Returns:
        A new StoredSecret instance.
    """
    return StoredSecret(
        secret_id=orm.secret_id,
        name=orm.name,
        ciphertext=orm.ciphertext,
        nonce=orm.nonce,
        algorithm=orm.algorithm,
        metadata=dict_to_storage_metadata(orm.secret_metadata),
        created_at=orm.created_at,
        updated_at=orm.updated_at,
    )


def update_orm(existing: SecretORM, secret: StoredSecret) -> None:
    """Update an existing SecretORM instance with values from StoredSecret.

    Copies all fields except secret_id and created_at.
    updated_at is updated to the new value from the secret model.

    Args:
        existing: The existing ORM instance to update (will be modified in place).
        secret: The Pydantic model with new values.
    """
    existing.name = secret.name
    existing.ciphertext = secret.ciphertext
    existing.nonce = secret.nonce
    existing.algorithm = secret.algorithm
    existing.secret_metadata = storage_metadata_to_dict(secret.metadata)
    existing.updated_at = secret.updated_at