"""Configuration for storage subsystem.

Loads settings from environment variables and .env file using pydantic-settings.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class StorageSettings(BaseSettings):
    """Storage configuration settings.

    All settings can be configured via environment variables or .env file.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    database_provider: Literal["sqlite", "postgres"] = Field(
        default="sqlite",
        description="Database provider to use",
    )

    database_url: str = Field(
        default="",
        description="Explicit database connection URL (overrides provider-specific defaults)",
    )

    db_path: str = Field(
        default_factory=lambda: str(Path.cwd() / "vault.db"),
        description="Path to SQLite database file",
    )

    sql_echo: bool = Field(
        default=False,
        description="Enable SQLAlchemy query logging",
    )

    @property
    def effective_database_url(self) -> str:
        """Return the effective database URL.

        Priority:
        1. DATABASE_URL (explicit connection string)
        2. For sqlite: sqlite:/// + DB_PATH
        3. For postgres: requires DATABASE_URL to be set
        """
        if self.database_url:
            return self.database_url

        if self.database_provider == "sqlite":
            return f"sqlite:///{self.db_path}"

        raise ValueError(
            "DATABASE_URL must be set when DATABASE_PROVIDER=postgres"
        )


@lru_cache(maxsize=1)
def get_settings() -> StorageSettings:
    """Return cached settings instance (singleton)."""
    return StorageSettings()


# Backward-compatible module-level constants
_settings = get_settings()
DATABASE_PROVIDER = _settings.database_provider
DATABASE_URL = _settings.database_url
DB_PATH = _settings.db_path
SQL_ECHO = _settings.sql_echo


def get_database_url() -> str:
    """Return the effective database URL (backward-compatible function)."""
    return _settings.effective_database_url