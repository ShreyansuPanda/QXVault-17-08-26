"""Exceptions related to the ACE gateway layer.

Only the subclass definition is required – all behaviour is inherited from
:class:`ace.exceptions.base.ACEError`.
"""

from __future__ import annotations

from .base import ACEError

__all__: list[str] = ["GatewayError"]


class GatewayError(ACEError):
    """Raised when a request cannot be processed by the gateway.

    Typical scenarios include malformed protocol payloads, authentication
    failures, or rate‑limit violations.
    """
