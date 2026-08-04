from __future__ import annotations

"""RiskRule – isolates the risk‑level contribution for a CryptoExecutionProfile.

Implements the BaseRule contract. It examines only the RiskProfile and, if present,
returns a mapping with the key ``risk_level`` whose value is the string value of
``RiskProfile.level``. No other concerns are handled.
"""

from typing import Mapping, Any

from ace.decision.rules.base_rule import BaseRule
from ace.models import RiskProfile, SecretClassification, SecurityPolicy


class RiskRule(BaseRule):
    """Extract the risk level from a RiskProfile.

    Returns {"risk_level": <level>} where <level> is the Enum ``value``.
    Returns an empty dict when ``risk`` is ``None``.
    """

    def evaluate(
        self,
        classification: SecretClassification | None,
        risk: RiskProfile | None,
        policy: SecurityPolicy | None,
        metadata: Mapping[str, Any] | None,
    ) -> Mapping[str, Any]:
        if risk is None:
            return {}
        return {"risk_level": risk.level.value}
