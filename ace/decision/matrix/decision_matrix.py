"""Decision matrix – simple selectors for static profiles.

The matrix contains no business logic; it merely exposes convenience
methods that return one of the pre‑defined :class:`CryptoExecutionProfile`
instances.  Future phases will replace these selectors with a rule‑based
engine that chooses a profile based on risk, policy, secret type, etc.
"""

from __future__ import annotations

from .profiles import (
    LOW_RISK_PROFILE,
    MEDIUM_RISK_PROFILE,
    HIGH_RISK_PROFILE,
    CRITICAL_RISK_PROFILE,
)


class DecisionMatrix:
    """Static selector for cryptographic profiles.

    The API is intentionally minimal – each method returns the concrete
    ``CryptoExecutionProfile`` that corresponds to a risk tier.  No
    evaluation is performed; the callers are responsible for deciding
    which selector to use.
    """

    @staticmethod
    def select_low() -> CryptoExecutionProfile:
        """Return the low‑risk profile."""
        return LOW_RISK_PROFILE

    @staticmethod
    def select_medium() -> CryptoExecutionProfile:
        """Return the medium‑risk profile."""
        return MEDIUM_RISK_PROFILE

    @staticmethod
    def select_high() -> CryptoExecutionProfile:
        """Return the high‑risk profile."""
        return HIGH_RISK_PROFILE

    @staticmethod
    def select_critical() -> CryptoExecutionProfile:
        """Return the critical‑risk profile."""
        return CRITICAL_RISK_PROFILE


__all__: list[str] = ["DecisionMatrix"]
