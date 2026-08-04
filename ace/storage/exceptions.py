"""Storage subsystem specific exceptions.

All storage errors inherit from the core ACE error hierarchy.
"""

from __future__ import annotations

from ace.exceptions.base import ACEError

__all__: list[str] = [
    "StorageError",
    "StorageValidationError",
    "DuplicateSecretError",
    "SecretNotFoundError",
]


class StorageError(ACEError):
    """Base class for storage‑related errors."""


class StorageValidationError(StorageError):
    """Raised when validation of a secret or payload fails."""


class DuplicateSecretError(StorageError):
    """Raised when attempting to store a secret with an identifier that already exists."""


class SecretNotFoundError(StorageError):
    """Raised when a requested secret cannot be found in the repository."""
