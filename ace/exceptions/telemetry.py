"""Exceptions related to telemetry and monitoring.

Subclasses inherit the complete metadata contract from :class:`ACEError`.
"""

from __future__ import annotations

from .base import ACEError

__all__: list[str] = ["TelemetryError"]


class TelemetryError(ACEError):
    """Raised when telemetry collection or reporting encounters an error.

    Examples include failure to send metrics to a remote collector, or
    misconfiguration of telemetry back‑ends.
    """
