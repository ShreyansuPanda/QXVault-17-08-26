"""SQLAlchemy ORM models for PostgreSQL storage.

These models represent the same data as StoredSecret Pydantic models
but are mapped to database tables via SQLAlchemy.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict

from sqlalchemy import JSON, DateTime, String
from sqlalchemy.dialects.postgresql import BYTEA, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class SecretORM(Base):
    """ORM model for the secrets table.

    Mirrors the structure of StoredSecret Pydantic model.
    Uses PostgreSQL-specific types: JSONB for metadata, BYTEA for binary data.
    The Python attribute 'secret_metadata' maps to database column 'metadata'
    to avoid conflict with SQLAlchemy's internal 'metadata' attribute.
    """

    __tablename__ = "secrets"

    secret_id: Mapped[str] = mapped_column(String(255), primary_key=True)
    name: Mapped[str] = mapped_column(String(512), nullable=False)
    ciphertext: Mapped[bytes] = mapped_column(BYTEA, nullable=False)
    nonce: Mapped[bytes] = mapped_column(BYTEA, nullable=False)
    algorithm: Mapped[str] = mapped_column(String(64), nullable=False)
    secret_metadata: Mapped[Dict[str, Any]] = mapped_column(
        "metadata",
        JSONB().with_variant(JSON, "sqlite"),
        nullable=False,
        default=dict,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    def __repr__(self) -> str:
        return f"<SecretORM(secret_id={self.secret_id!r}, name={self.name!r})>"