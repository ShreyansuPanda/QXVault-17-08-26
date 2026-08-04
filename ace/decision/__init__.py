"""Decision package.

Exports the rule abstraction (BaseRule) and the decision matrix
infrastructure.  The matrix currently provides static profile selectors
that will be integrated into the AdaptiveDecisionEngine in later
phases.
"""

# Re‑export the rule base class for external import.
from .rules.base_rule import BaseRule

# Re‑export the matrix API.
from .matrix.decision_matrix import DecisionMatrix

# Re‑export the new AdaptiveProfileSelector.
from .selector.profile_selector import AdaptiveProfileSelector
