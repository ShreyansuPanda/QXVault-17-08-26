"""Exceptions concerning storage interactions.

At this stage the storage subsystem is only a placeholder, but the exception
class provides a consistent contract for future implementations.
"""

from __future__ import annotations

from .base import ACEError

__all__: list[str] = ["StorageError"]


class StorageError(ACEError):
    """Raised when a storage backend reports an error.

    This could be connectivity issues, permission errors, or data‑integrity
    violations.
    """
