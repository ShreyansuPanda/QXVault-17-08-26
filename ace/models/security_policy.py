"""Abstract Security Policy model.

Describes *what* security guarantees must be provided, without referencing any
implementation details such as specific cryptographic algorithms.
"""

from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

__all__: list[str] = ["SecurityPolicy"]


class SecurityLevel(str, Enum):
    """Abstract security level classifications."""

    UNKNOWN = "unknown"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SecurityPolicy(BaseModel):
    """Immutable contract describing required security properties.

    The model intentionally contains no algorithm identifiers or low‑level
    configuration details. It focuses on declarative requirements that future
    subsystems (Crypto Selector, Storage, etc.) must satisfy.
    """

    model_config = ConfigDict(frozen=True)

    encryption_required: bool = Field(..., description="Whether encryption must be applied.")
    minimum_security_level: SecurityLevel = Field(..., description="Minimum abstract security level.")
    integrity_verification_required: bool = Field(..., description="Require integrity checks.")
    confidentiality_required: bool = Field(..., description="Require confidentiality protection.")
    availability_required: bool = Field(..., description="Require high availability guarantees.")
    authentication_required: bool = Field(..., description="Require authentication for access.")
    audit_logging_required: bool = Field(..., description="Require audit logging.")
    tamper_detection_required: bool = Field(..., description="Require tamper detection mechanisms.")
    post_quantum_ready_required: bool = Field(..., description="Require post‑quantum ready crypto.")
    hybrid_encryption_allowed: bool = Field(..., description="Allow hybrid encryption schemes.")
    key_rotation_enabled: bool = Field(..., description="Enable periodic key rotation.")
    rotation_interval: Optional[str] = Field(None, description="Rotation interval (e.g., '30d'), None if disabled.")
    migration_allowed: bool = Field(..., description="Allow key migration.")
    versioning_required: bool = Field(..., description="Require versioning of secrets.")
    compliance_requirements: List[str] = Field(default_factory=list, description="Compliance constraints.")
    storage_isolation_required: bool = Field(..., description="Require isolated storage.")
    hardware_protection_preferred: bool = Field(..., description="Prefer hardware security modules.")
    key_escrow_allowed: bool = Field(..., description="Allow key escrow.")
    multi_party_approval_required: bool = Field(..., description="Require multi‑party approval for critical actions.")
    disaster_recovery_required: bool = Field(..., description="Require disaster recovery provisions.")
    business_criticality: str = Field(..., description="Business criticality descriptor.")
    operational_constraints: List[str] = Field(default_factory=list, description="Additional operational constraints.")
