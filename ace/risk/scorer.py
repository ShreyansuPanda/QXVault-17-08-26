"""Risk scoring component.

Combines normalized factor values using predefined weights to produce an
overall numeric score and risk level.
"""

from __future__ import annotations

from typing import List

from ace.risk.models import RiskFactorResult, RiskScore, RiskLevel, RiskConfidence

__all__: list[str] = ["RiskScorer"]


class RiskScorer:
    """Calculate an overall risk score and level.

    The algorithm is a deterministic weighted sum. Confidence is derived from
    the spread of factor values – for simplicity we set it to HIGH.
    """

    def score(self, factors: List[RiskFactorResult]) -> tuple[RiskScore, RiskLevel, RiskConfidence]:
        """Compute score, level, and confidence.

        Returns:
            (RiskScore, RiskLevel, RiskConfidence)
        """
        total_weight = sum(f.factor.weight for f in factors)
        if total_weight == 0:
            overall = 0
        else:
            weighted_sum = sum(f.normalized_value * f.factor.weight for f in factors)
            # Scale to 0‑100
            overall = int(round((weighted_sum / total_weight) * 100))
        # Determine risk level based on thresholds
        if overall < 25:
            level = RiskLevel.LOW
        elif overall < 50:
            level = RiskLevel.MEDIUM
        elif overall < 75:
            level = RiskLevel.HIGH
        else:
            level = RiskLevel.CRITICAL
        confidence = RiskConfidence.HIGH
        return RiskScore(value=overall), level, confidence
