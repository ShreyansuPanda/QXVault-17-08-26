"""Data‑driven secret classification.

The classifier iterates over a list of lightweight rule objects. Each rule
provides a ``matches`` callable and the associated classification information.
Confidence is accumulated from three sources (secret_type, name, labels) as
specified in the sprint requirements.
"""

from __future__ import annotations

from typing import Callable, List, Mapping

from .models import SecretCategory, SecretClassification


class _Rule:
    """Simple rule container.

    * ``matches`` – a callable that receives ``secret_type``, ``name`` and ``labels``
      and returns ``True`` when the rule applies.
    * ``category`` – the :class:`SecretCategory` to assign when the rule matches.
    * ``source`` – a short description of the attribute that triggered the rule.
    * ``reason`` – human‑readable explanation for the rule.
    """

    def __init__(self, matches: Callable[[str, str, Mapping[str, str]], bool],
                 category: SecretCategory,
                 source: str,
                 reason: str) -> None:
        self.matches = matches
        self.category = category
        self.source = source
        self.reason = reason

    def evaluate(self, secret_type: str, name: str, labels: Mapping[str, str]) -> bool:
        return self.matches(secret_type, name, labels)


def _contains_keyword(text: str, keyword: str) -> bool:
    return keyword.lower() in text.lower()


# ---------------------------------------------------------------------
# Rule definitions – ordered by priority (first match wins).
# ---------------------------------------------------------------------
_RULES: List[_Rule] = [
    _Rule(
        matches=lambda st, n, l: st.upper() == "API_KEY",
        category=SecretCategory.API_KEY,
        source="secret_type",
        reason="secret_type is API_KEY",
    ),
    _Rule(
        matches=lambda st, n, l: st.upper() == "TOKEN",
        category=SecretCategory.TOKEN,
        source="secret_type",
        reason="secret_type is TOKEN",
    ),
    _Rule(
        matches=lambda st, n, l: _contains_keyword(n, "jwt"),
        category=SecretCategory.JWT,
        source="name",
        reason="name contains 'jwt'",
    ),
    _Rule(
        matches=lambda st, n, l: _contains_keyword(n, "cert"),
        category=SecretCategory.SSL_CERT,
        source="name",
        reason="name contains 'cert'",
    ),
    _Rule(
        matches=lambda st, n, l: _contains_keyword(n, "database"),
        category=SecretCategory.DATABASE_PASSWORD,
        source="name",
        reason="name contains 'database'",
    ),
]


def classify_secret(secret_type: str, name: str, labels: Mapping[str, str] | None) -> SecretClassification:
    """Classify a secret using the rule set.

    Confidence is calculated from three independent evidence sources:
    * secret_type match contributes 0.6
    * name match contributes 0.2
    * label match contributes 0.2 (only the first matching label is used).
    The final confidence is capped at ``1.0``.
    """

    st = secret_type or ""
    n = name or ""
    lbls = labels or {}

    # Default classification – will be overridden on first rule match.
    classification = SecretClassification(
        category=SecretCategory.OTHER,
        confidence=0.0,
        source="default",
        reasoning=["no rule matched"],
    )

    confidence = 0.0
    # Evaluate rules in order – first match wins for category.
    for rule in _RULES:
        if rule.evaluate(st, n, lbls):
            classification = SecretClassification(
                category=rule.category,
                confidence=0.0,  # will be filled after confidence aggregation
                source=rule.source,
                reasoning=[rule.reason],
            )
            # Evidence from secret_type or name (depending on source)
            if rule.source == "secret_type":
                confidence += 0.6
            else:
                confidence += 0.2
            break
    # Labels – simple deterministic contribution.
    # Known label keys that reinforce a specific category.
    label_contributions = {
        "environment": {"production": 0.2},
        "service": {"database": (SecretCategory.DATABASE_PASSWORD, 0.2)},
        "auth": {"jwt": (SecretCategory.JWT, 0.2)},
    }
    for key, mapping in label_contributions.items():
        if key in lbls:
            val = lbls[key].lower()
            # direct confidence bump
            if isinstance(mapping, dict) and val in mapping:
                contrib = mapping[val]
                if isinstance(contrib, tuple):
                    cat, boost = contrib
                    if cat == classification.category:
                        confidence += boost
                else:
                    confidence += contrib
    # Cap confidence at 1.0
    confidence = min(confidence, 1.0)
    # Update classification confidence and keep reasoning from rule.
    classification = SecretClassification(
        category=classification.category,
        confidence=confidence,
        source=classification.source,
        reasoning=classification.reasoning,
    )
    return classification