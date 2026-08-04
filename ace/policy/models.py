"""Immutable models for the Policy Decision Engine.

All models are frozen and contain only declarative security requirements.
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field

from ace.risk.models import RiskLevel
from ace.models import SecurityPolicy

__all__: list[str] = [
    "PolicyRequirement",
    "PolicyDecision",
    "PolicyRule",
    "PolicyValidationResult",
    "SecurityPolicy",
]


class PolicyRequirement(BaseModel):
    """Declarative security requirements derived from a rule.
    """

    model_config = ConfigDict(frozen=True)
    encryption_required: bool = Field(..., description="Require encryption.")
    post_quantum_ready_required: bool = Field(..., description="Require post‑quantum readiness.")
    integrity_verification_required: bool = Field(..., description="Require integrity verification.")
    rotation_interval: str = Field(..., description="Key rotation interval, e.g. '30d'.")
    audit_logging_required: bool = Field(..., description="Require audit logging.")
    hybrid_encryption_allowed: bool = Field(..., description="Allow hybrid encryption schemes.")
    # Additional flags can be added without breaking existing contracts.


class PolicyDecision(BaseModel):
    """Result of aggregating all matching ``PolicyRequirement`` objects.
    """

    model_config = ConfigDict(frozen=True)
    requirements: List[PolicyRequirement] = Field(..., description="All matched requirements.")


class PolicyRule(BaseModel):
    """Typed rule mapping a ``RiskLevel`` to a ``PolicyRequirement``.
    """

    model_config = ConfigDict(frozen=True)
    risk_level: RiskLevel = Field(..., description="Risk level this rule applies to.")
    requirement: PolicyRequirement = Field(..., description="Requirement for the given risk level.")


class PolicyValidationResult(BaseModel):
    """Result of validating a ``SecurityPolicy``.
    """

    model_config = ConfigDict(frozen=True)
    is_valid: bool = Field(..., description="Overall validation status.")
    errors: List[str] = Field(default_factory=list, description="Validation error messages.")
