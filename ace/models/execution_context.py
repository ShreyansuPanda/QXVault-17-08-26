"""Model representing the complete state of a single ACE request.

The ExecutionContext aggregates request‑level data throughout its processing lifecycle.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional, NewType, Any

from pydantic import BaseModel, ConfigDict, Field

# Forward references – actual classes are defined in sibling modules.
from .request import Request
from .secret import Secret
from .metadata import SecretMetadata
from .risk_profile import RiskProfile
from .security_policy import SecurityPolicy
from .decision_report import DecisionReport
from .crypto_profile import CryptoProfile
from .encryption_result import EncryptionResult
from .storage_result import StorageResult
from .audit_event import AuditEvent
from .crypto_execution_profile import CryptoExecutionProfile
from .telemetry_event import TelemetryEvent
from ace.classification.models import SecretClassification
# Import EncryptedPayload for runtime evaluation of forward reference
from ..crypto.models import EncryptedPayload

# Strongly‑typed execution identifiers and pipeline enums
ContextId = NewType('ContextId', str)

class PipelineStage(str, Enum):
    """Stages of the ACE processing pipeline."""

    INGESTION = "ingestion"
    RISK_EVALUATION = "risk_evaluation"
    POLICY_EVALUATION = "policy_evaluation"
    ENCRYPTION = "encryption"
    STORAGE = "storage"
    AUDIT = "audit"
    TELEMETRY = "telemetry"
    COMPLETED = "completed"

class ProcessingState(str, Enum):
    """Current processing state of the execution context."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILURE = "failure"

__all__: list[str] = [
    "ExecutionContext",
    "ContextId",
    "PipelineStage",
    "ProcessingState",
]


class ExecutionContext(BaseModel):
    """Aggregates request‑level data throughout its processing lifecycle.
    """

    model_config = ConfigDict(frozen=True)

    request: Request = ...
    secret: Secret = ...
    metadata: Optional[SecretMetadata] = None
    context_id: ContextId = Field(..., description="Unique execution context identifier")
    pipeline_stage: Optional[PipelineStage] = None
    processing_state: Optional[ProcessingState] = None
    start_time: datetime = Field(..., description="Timestamp when processing started")
    end_time: Optional[datetime] = Field(None, description="Timestamp when processing finished")
    risk_profile: Optional[Any] = None
    security_policy: Optional[SecurityPolicy] = None
    encrypted_payload: Optional[EncryptedPayload] = None
    decision_report: Optional[DecisionReport] = None
    crypto_profile: Optional[CryptoProfile] = None
    encryption_result: Optional[EncryptionResult] = None
    storage_result: Optional[StorageResult] = None
    audit_event: Optional[AuditEvent] = None
    telemetry_event: Optional[TelemetryEvent] = None
    # New decision‑pipeline extensions (all optional to preserve backward compatibility)
    classification: Optional[SecretClassification] = None
    # policy_decision field removed – security requirements are now read directly from ``security_policy``
    crypto_execution_profile: Optional[CryptoExecutionProfile] = None
