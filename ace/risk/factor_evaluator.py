"""Risk factor evaluation component.

Computes raw and normalized values for each defined risk factor.
The logic is deterministic and based solely on the secret's type and
environment.
"""

from __future__ import annotations

from typing import List

from ace.models import Secret, ExecutionContext
from ace.risk.models import RiskFactor, RiskFactorResult
from ace.risk.weights import WEIGHTS

__all__: list[str] = ["RiskFactorEvaluator"]


class RiskFactorEvaluator:
    """Evaluate independent risk factors.

    Each factor is evaluated in isolation; the results are collected for later
    scoring.
    """

    def _factor_definition(self, name: str) -> RiskFactor:
        """Create a ``RiskFactor`` instance from the central ``WEIGHTS`` map.
        """
        weight = WEIGHTS.get(name, 0.0)
        description = f"Evaluation of {name.replace('_', ' ')}"
        return RiskFactor(name=name, description=description, weight=weight)

    def evaluate(self, secret: Secret, context: ExecutionContext) -> List[RiskFactorResult]:
        """Return a list of evaluated ``RiskFactorResult`` objects.
        """
        results: List[RiskFactorResult] = []
        # Simple deterministic raw values based on secret type and environment.
        secret_type = secret.secret_type.name.lower()
        env = getattr(context.metadata, "environment", "unknown").lower()
        for factor_name in WEIGHTS.keys():
            factor = self._factor_definition(factor_name)
            # Deterministic raw value logic (0‑1 range)
            if factor_name == "sensitivity":
                raw = 1.0 if secret_type in {"password", "private_key", "signing_key"} else 0.5
            elif factor_name == "exposure":
                raw = 1.0 if env == "production" else 0.3
            elif factor_name == "business_impact":
                raw = 0.8 if secret_type in {"encryption_key", "signing_key"} else 0.4
            elif factor_name == "compliance":
                raw = 0.9 if secret_type == "certificate" else 0.2
            elif factor_name == "availability":
                raw = 0.6
            else:
                raw = 0.0
            # Normalized value is the same as raw in this simple model.
            normalized = raw
            reason = f"Derived from secret_type '{secret_type}' and environment '{env}'"
            results.append(
                RiskFactorResult(
                    factor=factor,
                    raw_value=raw,
                    normalized_value=normalized,
                    reason=reason,
                )
            )
        return results
