"""Model for an audit log entry generated during request processing.

Purpose:
    Captures who performed what action on which target and the outcome.
Owner:
    Audit Service
Created By:
    Various subsystems emitting audit records
Consumed By:
    Logging infrastructure, Compliance analysts
Lifecycle:
    Created when an auditable action occurs and persisted for audit retention.
Example:
    >>> from ace.models import AuditEvent
    >>> ae = AuditEvent(
    ...     actor="crypto_engine",
    ...     action="encrypt",
    ...     timestamp=datetime.utcnow(),
    ...     target="secret-001",
    ...     outcome="success",
    ...     request_id="req-123",
    ...     severity=SeverityLevel.INFO,
    ...     category=AuditCategory.ACCESS,
    ... )
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field

__all__: list[str] = ["AuditEvent", "SeverityLevel", "AuditCategory"]


class SeverityLevel(str, Enum):
    """Severity levels for audit events."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AuditCategory(str, Enum):
    """Broad categories for audit events."""

    ACCESS = "access"
    CHANGE = "change"
    CONFIGURATION = "configuration"
    AUTHENTICATION = "authentication"
    OTHER = "other"


class AuditEvent(BaseModel):
    """Immutable audit log entry."""

    model_config = ConfigDict(frozen=True)

    actor: str = Field(..., description="Component that performed the action")
    action: str = Field(..., description="Action name, e.g., encrypt, store")
    timestamp: datetime = Field(..., description="When the action occurred")
    target: str = Field(..., description="Identifier of the object acted upon")
    outcome: str = Field(..., description="Result of the action (success, failure)")
    request_id: str = Field(..., description="Associated request identifier")
    severity: SeverityLevel = Field(..., description="Severity level of the audit event")
    category: AuditCategory = Field(..., description="Category of the audit event")
