"""Base exception class for the Adaptive Cryptography Engine.

All domain‑specific exceptions inherit from :class:`ACEError`.  The class stores a
human‑readable message together with structured metadata that can be used for
logging, API responses, or automated remediation.
"""

from __future__ import annotations

from typing import Any, Mapping

__all__: list[str] = ["ACEError"]


class ACEError(Exception):
    """Root of the ACE exception hierarchy.

    Attributes:
        message: Human‑readable description of the error.
        error_code: A short, machine‑readable identifier.  Projects can define a
            catalog of codes; this field is optional but recommended.
        details: Additional context – typically a mapping of free‑form keys.
        recommended_action: Suggested remedial step for the caller.
    """

    def __init__(
        self,
        message: str,
        error_code: str | None = None,
        details: Mapping[str, Any] | None = None,
        recommended_action: str | None = None,
    ) -> None:
        super().__init__(message)
        self.message: str = message
        self.error_code: str | None = error_code
        self.details: Mapping[str, Any] = details or {}
        self.recommended_action: str | None = recommended_action

    def __str__(self) -> str:
        return self.message

    def to_dict(self) -> dict[str, Any]:
        """Serialise the exception into a plain ``dict``.

        The structure mirrors the attributes defined in ``__init__`` and is
        suitable for JSON encoding.
        """
        return {
            "message": self.message,
            "error_code": self.error_code,
            "details": dict(self.details),
            "recommended_action": self.recommended_action,
        }
