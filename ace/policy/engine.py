"""PolicyEngine – orchestrates the Policy Decision Engine.

Consumes a ``RiskProfile`` and produces an immutable ``SecurityPolicy`` that
describes *what* security guarantees must be enforced.
"""

from __future__ import annotations

from ace.models import ExecutionContext
from ace.risk.models import RiskProfile
from .rule_engine import RuleEngine
from .evaluator import PolicyEvaluator
from .policy_builder import PolicyBuilder
from .validator import PolicyValidator

__all__: list[str] = ["PolicyEngine"]


class PolicyEngine:
    # class‑level placeholder allowing tests to monkey‑patch the builder
    _builder: PolicyBuilder = PolicyBuilder()
    """Pipeline stage that derives a ``SecurityPolicy`` from a ``RiskProfile``.
    """

    def __init__(self) -> None:
        self._rule_engine = RuleEngine()
        self._evaluator = PolicyEvaluator()
        # Allow the builder to be overridden via class attribute (e.g., in tests).
        # If a subclass or monkey‑patch sets ``_builder`` on the class, use that;
        # otherwise default to a fresh PolicyBuilder instance.
        self._builder = getattr(self.__class__, "_builder", PolicyBuilder())
        self._validator = PolicyValidator()

    def execute(self, context: ExecutionContext) -> ExecutionContext:
        """Enrich ``context`` with a validated ``SecurityPolicy``.

        Raises:
            ValueError: If ``RiskProfile`` is missing.
            PolicyError: If the constructed policy fails validation.
        """
        if not getattr(context, "risk_profile", None):
            raise ValueError("ExecutionContext missing required RiskProfile for PolicyEngine.")
        risk_profile: RiskProfile = context.risk_profile
        # Rule matching.
        requirements = self._rule_engine.evaluate(risk_profile)
        # Merge / resolve conflicts.
        decision = self._evaluator.evaluate(requirements)
        # Build concrete policy.
        policy = self._builder.build(decision)
        # Validate policy integrity.
        self._validator.validate(policy)
        # ExecutionContext is immutable – create a new copy with the policy attached.
        enriched = context.model_copy(update={"security_policy": policy})
        return enriched
