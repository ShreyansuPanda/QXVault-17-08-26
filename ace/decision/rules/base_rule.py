"""Abstract base class for Adaptive Decision Engine rules.

Each rule encapsulates a tiny, pure‑function piece of decision logic.  A rule
receives the same four inputs that the current ``AdaptiveDecisionEngine``
passes to its internal ``_Rule`` dataclass:

* ``classification`` – ``ace.models.SecretClassification | None``
* ``risk``          – ``ace.models.RiskProfile | None``
* ``policy``        – ``ace.models.SecurityPolicy | None``
* ``metadata``      – ``dict`` (arbitrary request metadata)

The rule must return a mapping of attribute names to values that should be
merged into a :class:`ace.models.CryptoExecutionProfile`.  The mapping may be
empty if the rule does not apply.

No rule mutates any external state; it is a pure data transformer.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Mapping, Any

# Import the concrete model types used in the decision‐engine contract.
from ace.models import SecretClassification, RiskProfile, SecurityPolicy


class BaseRule(ABC):
    """Contract for a decision rule.

    Implementations must provide :meth:`evaluate` which receives the four inputs
    described above and returns a ``Mapping[str, Any]`` representing a partial
    ``CryptoExecutionProfile`` contribution.
    """

    @abstractmethod
    def evaluate(
        self,
        classification: SecretClassification | None,
        risk: RiskProfile | None,
        policy: SecurityPolicy | None,
        metadata: Mapping[str, Any] | None,
    ) -> Mapping[str, Any]:
        """Return a dictionary of profile fields contributed by this rule.

        The returned mapping may be empty.  Keys must correspond to attribute
        names of :class:`ace.models.CryptoExecutionProfile`.
        """
        raise NotImplementedError
