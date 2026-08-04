"""Model representing an incoming ACE request.

Purpose:
    Captures the metadata of a request that triggers ACE processing.
Owner:
    Request Router
Created By:
    Ingress Service
Consumed By:
    All ACE subsystems (risk, policy, crypto, storage, etc.)
Lifecycle:
    Instantiated at request entry, passed through the execution pipeline, and
    discarded after the response is generated.
Example:
    >>> from ace.models import Request
    >>> req = Request(
    ...     request_id="req-123",
    ...     operation="encrypt",
    ...     timestamp=datetime.utcnow(),
    ...     user_id="user-42",
    ...     project_id="proj-7",
    ...     correlation_id="corr-99",
    ... )
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import NewType

from pydantic import BaseModel, ConfigDict, Field

__all__: list[str] = ["Request"]


from typing import NewType, Literal

# Strongly‑typed ID value objects
RequestId = NewType('RequestId', str)
UserId = NewType('UserId', str)
ProjectId = NewType('ProjectId', str)
CorrelationId = NewType('CorrelationId', str)

class Operation(str, Enum):
    """Supported ACE request operations."""

    ENCRYPT = "encrypt"
    DECRYPT = "decrypt"
    STORE = "store"
    RETRIEVE = "retrieve"
    DELETE = "delete"

class Request(BaseModel):
    def _replace(self, **updates) -> "Request":
        """Back‑compatible helper returning a copy with updated fields.

        Used by legacy test code that expected the old ``namedtuple`` ``_replace``
        method. Delegates to Pydantic's ``model_copy``.
        """
        return self.model_copy(update=updates)
    """Incoming request metadata.

    Attributes:
        request_id: Strongly‑typed unique identifier for the request.
        operation: Enumerated operation name.
        timestamp: Time at which the request was received.
        user_id: Strongly‑typed user identifier.
        project_id: Strongly‑typed project identifier.
        correlation_id: Strongly‑typed correlation identifier for tracing.
    """

    model_config = ConfigDict(frozen=True)

    request_id: RequestId = Field(..., description="Unique request identifier")
    operation: Operation = Field(..., description="Requested operation")
    timestamp: datetime = Field(..., description="Request receipt timestamp")
    user_id: UserId = Field(..., description="User identifier")
    project_id: ProjectId = Field(..., description="Project identifier")
    correlation_id: CorrelationId = Field(..., description="Correlation identifier for tracing")
