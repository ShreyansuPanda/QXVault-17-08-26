"""Generic API response wrapper used by the dashboard service layer.

The backend already returns a ``SuccessResponse`` containing ``message`` and a
``data`` payload. For the UI we expose a thin ``ApiResponse`` class that can be
parameterised with any data type.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar, Optional

T = TypeVar("T")

__all__: list[str] = ["ApiResponse"]


@dataclass
class ApiResponse(Generic[T]):
    """Typed representation of a successful API call.

    Attributes:
        message: Human‑readable description from the backend.
        data: The payload object (may be ``None`` for delete operations).
    """

    message: str
    data: Optional[T] = None
