"""Adaptive Crypto Selector – thin wrapper around the rule‑based decision engine.

It receives a :class:`ace.models.RiskProfile`, a :class:`ace.models.SecurityPolicy`
and a :class:`ace.models.SecretClassification` (via the ExecutionContext) and
produces a :class:`ace.models.CryptoExecutionProfile` that the Crypto Engine will
use. The heavy lifting is delegated to :class:`ace.adaptive_decision_engine.AdaptiveDecisionEngine`.
"""

from __future__ import annotations

from ace.adaptive_decision_engine import AdaptiveDecisionEngine
from ace.models import RiskProfile, SecurityPolicy, CryptoExecutionProfile, SecretClassification

__all__: list[str] = ["AdaptiveCryptoSelector"]


class AdaptiveCryptoSelector:
    """Facade exposing a ``select`` method compatible with existing pipeline code.
    """

    def __init__(self) -> None:
        self._engine = AdaptiveDecisionEngine()

    def select(
        self,
        risk: RiskProfile,
        policy: SecurityPolicy,
        classification: SecretClassification | None = None,
        metadata: dict | None = None,
    ) -> CryptoExecutionProfile:
        """Delegate to :class:`AdaptiveDecisionEngine`.
        """
        return self._engine.decide(classification, risk, policy, metadata or {})