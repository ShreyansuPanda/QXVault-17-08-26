"""Typed rule engine for the Policy Decision Engine.

Matches ``PolicyRule`` objects against a ``RiskProfile`` using strong types.
"""

from __future__ import annotations

from typing import List

from ace.risk.models import RiskProfile
from .models import PolicyRequirement, PolicyRule
from .rules import POLICY_RULES

__all__: list[str] = ["RuleEngine"]


class RuleEngine:
    """Stateless evaluator that returns matching ``PolicyRequirement`` objects.
    """

    def evaluate(self, profile: RiskProfile) -> List[PolicyRequirement]:
        """Collect requirements whose ``risk_level`` matches ``profile.level``.
        """
        matches: List[PolicyRequirement] = []
        for rule in POLICY_RULES:
            if rule.risk_level == profile.level:
                matches.append(rule.requirement)
        return matches
