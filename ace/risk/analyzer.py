"""RiskAnalyzer – orchestrates the Risk Intelligence Engine.

Executes the full pipeline: classification → threat analysis → factor evaluation →
scoring → profile construction. The resulting ``RiskProfile`` is attached to the
provided ``ExecutionContext`` and the enriched context is returned.
"""

from __future__ import annotations

from ace.models import ExecutionContext
from ace.risk.models import RiskProfile
from ace.risk.classifier import SecretClassifier
from ace.risk.threat_analyzer import ThreatAnalyzer
from ace.risk.factor_evaluator import RiskFactorEvaluator
from ace.risk.scorer import RiskScorer
from ace.risk.profile_builder import RiskProfileBuilder

__all__: list[str] = ["RiskAnalyzer"]


class RiskAnalyzer:
    """Orchestrator for risk intelligence.

    It does not perform any decision‑making beyond constructing the ``RiskProfile``.
    """

    def __init__(self) -> None:
        self.classifier = SecretClassifier()
        self.threat_analyzer = ThreatAnalyzer()
        self.factor_evaluator = RiskFactorEvaluator()
        self.scorer = RiskScorer()
        self.profile_builder = RiskProfileBuilder()

    def execute(self, context: ExecutionContext) -> ExecutionContext:
        """Run the full risk analysis pipeline and enrich ``context``.

        Args:
            context: The execution context containing the secret and metadata.
        Returns:
            The same ``ExecutionContext`` instance with ``risk_profile`` populated.
        """
        # Classification
        classification = self.classifier.classify(context.secret)
        # Threat analysis
        threat_profile = self.threat_analyzer.analyze(context)
        # Factor evaluation
        factors = self.factor_evaluator.evaluate(context.secret, context)
        # Scoring
        score, level, confidence = self.scorer.score(factors)
        # Build final profile
        risk_profile: RiskProfile = self.profile_builder.build(
            classification=classification,
            threat_profile=threat_profile,
            factors=factors,
            score=score,
            level=level,
            confidence=confidence,
        )
        # Attach to context – ExecutionContext is immutable; we need to create a new one.
        # Since ExecutionContext is a frozen pydantic model, we use ``model_copy``.
        enriched_context = context.model_copy(update={"risk_profile": risk_profile})
        return enriched_context
