"""Domain models for the Adaptive Cryptography Engine (ACE).

Each model is a Pydantic v2 ``BaseModel`` that represents immutable data used by
subsystems.  Models contain only validation, serialization and documentation –
no business logic.
"""

from __future__ import annotations

# Export all public model classes
from .request import Request, Operation
from .secret import Secret, SecretType
from .metadata import SecretMetadata
from .execution_context import (
    ExecutionContext,
    ContextId,
    PipelineStage,
    ProcessingState,
)
from .risk_profile import RiskProfile
from .security_policy import SecurityPolicy, SecurityLevel
from .decision_report import DecisionReport
from .crypto_profile import CryptoProfile
from .encryption_result import EncryptionResult
from .storage_result import StorageResult
from .audit_event import AuditEvent, SeverityLevel, AuditCategory
from .telemetry_event import TelemetryEvent
from ace.classification.models import SecretClassification
from .crypto_execution_profile import CryptoExecutionProfile

__all__: list[str] = [
    "Request",
    "Operation",
    "Secret",
    "SecretType",
    "SecretMetadata",
    "ExecutionContext",
    "ContextId",
    "PipelineStage",
    "ProcessingState",
    "RiskProfile",
    "SecurityPolicy",
    "SecurityLevel",
    "SecretClassification",
    "DecisionReport",
    "CryptoProfile",
    "EncryptionResult",
    "StorageResult",
    "AuditEvent",
    "SeverityLevel",
    "AuditCategory",
    "TelemetryEvent",
        "CryptoExecutionProfile",
]

# Resolve forward references for Pydantic v2 models.
# ExecutionContext references EncryptedPayload, which is defined in
# ``ace.crypto.models``. The import above pulls in ``ExecutionContext`` but
# the type may still be a forward reference until the ``EncryptedPayload``
# model is loaded. Calling ``model_rebuild`` after the module imports ensures
# the forward reference is resolved without altering the architecture.
from .execution_context import ExecutionContext
ExecutionContext.model_rebuild()
