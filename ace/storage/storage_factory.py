"""Storage provider factory.

Selects and returns the appropriate storage provider based on configuration.
"""

from __future__ import annotations

from .config import get_settings
from .provider import StorageProvider


def get_provider() -> StorageProvider:
    """Return the configured storage provider instance.

    Currently supports SQLiteProvider and PostgresProvider.
    """
    settings = get_settings()

    if settings.database_provider == "sqlite":
        from .sqlite_provider import SQLiteProvider

        return SQLiteProvider(settings.db_path)

    if settings.database_provider == "postgres":
        from .postgres_provider import PostgresProvider

        return PostgresProvider()

    raise ValueError(f"Unknown DATABASE_PROVIDER: {settings.database_provider}")