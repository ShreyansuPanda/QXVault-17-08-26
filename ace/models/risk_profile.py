"""Model representing the evaluated risk posture of a secret.

Purpose:
    Supplies a quantified risk assessment used by policy evaluation.
Owner:
    Risk Intelligence Engine
Created By:
    Risk Analyzer
Consumed By:
    Policy Engine, Decision Service
Lifecycle:
    Created during risk analysis and discarded after decision making.
Example:
    >>> from ace.models import RiskProfile
    >>> rp = RiskProfile(
    ...     risk_score=7.5,
    ...     risk_level="high",
    ...     sensitivity="confidential",
    ...     threats=["brute_force"],
    ...     compliance_flags=["PCI-DSS"],
    ...     confidence=0.92,
    ...     reasoning="Multiple failed login attempts",
    ...     recommendations=["rotate_key"],
    ... )
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field
from ace.constants.risk import RiskLevel

__all__: list[str] = ["RiskProfile"]


class RiskProfile(BaseModel):
    """Immutable container for risk evaluation results."""

    model_config = ConfigDict(frozen=True)

    risk_score: float = Field(..., description="Numeric risk score, typically 0‑10")
    risk_level: RiskLevel = Field(..., description="Discrete risk classification")
    sensitivity: str = Field(..., description="Data sensitivity descriptor")
    threats: List[str] = Field(..., description="List of identified threat vectors")
    compliance_flags: List[str] = Field(..., description="Compliance related flags")
    confidence: float = Field(..., description="Confidence in the risk assessment (0‑1)")
    reasoning: str = Field(..., description="Human‑readable explanation")
    recommendations: List[str] = Field(..., description="Suggested mitigations")
