"""Risk profile construction component.

Aggregates all intermediate results into a single immutable ``RiskProfile``.
"""

from __future__ import annotations

from ace.models import ExecutionContext
from ace.risk.models import (
    RiskProfile,
    ThreatProfile,
    RiskFactorResult,
    RiskScore,
    RiskLevel,
    RiskConfidence,
)

__all__: list[str] = ["RiskProfileBuilder"]


class RiskProfileBuilder:
    """Create a :class:`RiskProfile` from analysis results.
    """

    def build(
        self,
        classification: str,
        threat_profile: ThreatProfile,
        factors: list[RiskFactorResult],
        score: RiskScore,
        level: RiskLevel,
        confidence: RiskConfidence,
    ) -> RiskProfile:
        """Construct the final ``RiskProfile``.

        Recommendations are derived deterministically from the risk level.
        """
        if level == RiskLevel.CRITICAL:
            recommendations = ["rotate secret immediately", "restrict access", "audit logs"]
        elif level == RiskLevel.HIGH:
            recommendations = ["rotate secret soon", "review access policies"]
        elif level == RiskLevel.MEDIUM:
            recommendations = ["monitor secret usage", "consider rotation"]
        else:
            recommendations = ["no immediate action required"]
        return RiskProfile(
            classification=classification,
            threat_profile=threat_profile,
            factors=factors,
            score=score,
            level=level,
            confidence=confidence,
            recommendations=recommendations,
        )
