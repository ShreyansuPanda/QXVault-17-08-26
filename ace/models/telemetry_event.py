"""Model representing telemetry data emitted by a subsystem.

Purpose:
    Provides performance and health metrics for monitoring.
Owner:
    Telemetry Service
Created By:
    Subsystems (crypto, storage, etc.)
Consumed By:
    Observability platform, Alerting system
Lifecycle:
    Emitted during request processing and retained according to telemetry
    retention policies.
Example:
    >>> from ace.models import TelemetryEvent
    >>> te = TelemetryEvent(
    ...     subsystem="crypto_engine",
    ...     duration_ms=12.5,
    ...     memory_usage_mb=15.2,
    ...     cpu_usage_percent=3.4,
    ...     latency_ms=5.0,
    ...     warnings=[],
    ...     errors=[],
    ...     request_id="req-123",
    ...     trace_id="trace-abc",
    ...     span_id="span-xyz",
    ... )
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field

__all__: list[str] = ["TelemetryEvent"]


class TelemetryEvent(BaseModel):
    """Immutable container for telemetry metrics of a subsystem."""

    model_config = ConfigDict(frozen=True)

    subsystem: str = Field(..., description="Name of the subsystem emitting telemetry")
    duration_ms: float = Field(..., description="Total duration of the operation in milliseconds")
    memory_usage_mb: float = Field(..., description="Memory usage during the operation")
    cpu_usage_percent: float = Field(..., description="CPU usage percentage during the operation")
    latency_ms: float = Field(..., description="Observed latency in milliseconds")
    warnings: List[str] = Field(..., description="Any warning messages generated")
    errors: List[str] = Field(..., description="Any error messages generated")
    request_id: str = Field(..., description="Associated request identifier for correlation")
    trace_id: str = Field(..., description="Distributed tracing identifier (trace)")
    span_id: str = Field(..., description="Span identifier within the trace")
