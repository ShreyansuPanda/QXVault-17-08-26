"""Pydantic models for the Risk Intelligence Engine.

All models are immutable (frozen) and represent structured risk information.
"""

from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

__all__: list[str] = [
    "RiskLevel",
    "RiskConfidence",
    "RiskScore",
    "RiskFactor",
    "RiskFactorResult",
    "ThreatProfile",
    "RiskProfile",
]


class RiskLevel(str, Enum):
    """Enumerated risk level categories."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskConfidence(str, Enum):
    """Confidence levels for the risk assessment."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RiskScore(BaseModel):
    """Overall numeric risk score (0‑100)."""

    model_config = ConfigDict(frozen=True)
    value: int = Field(..., ge=0, le=100, description="Overall risk score")


class RiskFactor(BaseModel):
    """Definition of a single risk factor.

    This model is static – it describes the factor itself.
    """

    model_config = ConfigDict(frozen=True)
    name: str = Field(..., description="Factor identifier")
    description: str = Field(..., description="Human readable description")
    weight: float = Field(..., ge=0.0, le=1.0, description="Weight for scoring (0‑1)")


class RiskFactorResult(BaseModel):
    """Observed value for a risk factor during evaluation.

    Includes raw, normalized values and a reason string.
    """

    model_config = ConfigDict(frozen=True)
    factor: RiskFactor = Field(..., description="Reference to the factor definition")
    raw_value: float = Field(..., description="Raw observed value")
    normalized_value: float = Field(..., ge=0.0, le=1.0, description="Value normalised to 0‑1")
    reason: str = Field(..., description="Why this value was chosen")


class ThreatProfile(BaseModel):
    """Structured representation of identified environmental threats."""

    model_config = ConfigDict(frozen=True)
    tags: List[str] = Field(..., description="List of identified threat tags")
    description: str = Field(..., description="Human readable description")


class RiskProfile(BaseModel):
    """Comprehensive risk profile attached to an ExecutionContext.
    """

    model_config = ConfigDict(frozen=True)
    classification: str = Field(..., description="Secret classification (e.g., API_KEY)")
    threat_profile: ThreatProfile = Field(..., description="Environmental threat information")
    factors: List[RiskFactorResult] = Field(..., description="Evaluated risk factors")
    score: RiskScore = Field(..., description="Overall risk score")
    level: RiskLevel = Field(..., description="Risk level derived from the score")
    confidence: RiskConfidence = Field(..., description="Confidence in the assessment")
    recommendations: List[str] = Field(default_factory=list, description="Non‑binding recommendations")
