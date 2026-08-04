"""Pydantic‑based configuration model for ACE.

The model reads configuration values from environment variables, a ``.env``
file (if present) and falls back to the defaults defined in
:mod:`ace.config.defaults`.  Validation is performed automatically by
Pydantic; no side‑effects such as logging configuration are performed here.
"""

from __future__ import annotations

from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from . import defaults

__all__: list[str] = ["Settings"]


class Settings(BaseSettings):
    """Root configuration model for ACE.

    The fields are grouped by logical categories.  Environment variables use the
    ``ACE_`` prefix; for example ``ACE_APP_NAME`` overrides ``APP_NAME``.
    """

    # General
    app_name: str = Field(default=defaults.APP_NAME)
    environment: str = Field(default=defaults.ENVIRONMENT)

    # Logging
    log_level: str = Field(default=defaults.LOG_LEVEL)
    log_format: str = Field(default=defaults.LOG_FORMAT)

    # Future crypto configuration placeholders
    default_crypto_algorithm: str = Field(
        default=defaults.DEFAULT_CRYPTO_ALGORITHM,
    )

    # Future storage configuration placeholders
    default_storage_provider: str = Field(
        default=defaults.DEFAULT_STORAGE_PROVIDER,
    )

    # Future telemetry configuration placeholders
    telemetry_enabled: bool = Field(
        default=defaults.TELEMETRY_ENABLED,
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="forbid",
        env_prefix="ACE_",
    )
    def as_dict(self) -> dict[str, Any]:
        """Return a plain ``dict`` representation of the settings.

        ``BaseSettings`` provides ``model_dump`` in newer Pydantic versions; this
        helper keeps a stable public API.
        """

        return self.model_dump()
