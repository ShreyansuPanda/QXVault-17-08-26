"""Vault storage subsystem.

Provides a clean, immutable API for persisting encrypted secrets using SQLite.
"""

from .service import VaultStorageService

__all__: list[str] = ["VaultStorageService"]
