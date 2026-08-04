"""Adaptive Profile Selection Engine.

This module implements a **pure, stateless** selector that chooses a concrete
:class:`ace.models.CryptoExecutionProfile` from the catalog defined in
``ace.decision.catalog``.  The selection logic follows the deterministic
priority order required by the specification:

1. Security policy overrides everything – if the policy explicitly requires a
   post‑quantum ready configuration we return the ``PQC_READY`` profile.
2. If the policy requires hybrid encryption we return ``HYBRID_AES_MLKEM``.
3. Otherwise we evaluate the ``RiskProfile`` (if present).  Critical or High
   risk maps to ``HIGH_SECURITY_AES``; Medium or Low risk maps to
   ``STANDARD_AES``.
4. If no risk information is available we fall back to ``STANDARD_AES``.

The selector **does not** perform any encryption, storage access, or pipeline
interaction – it merely returns a reference to an already‑defined immutable
profile.
"""

from __future__ import annotations

from typing import Optional, Mapping, Any

from ace.models import RiskProfile, SecurityPolicy, SecretClassification
from ace.models.crypto_execution_profile import CryptoExecutionProfile
from ace.decision.catalog import CRYPTO_PROFILES

# ---------------------------------------------------------------------------
# Public selector
# ---------------------------------------------------------------------------

class AdaptiveProfileSelector:
    """Stateless selector that picks a cryptographic profile from the catalog.

    The selector is intentionally lightweight – it receives the contextual
    artefacts that the Adaptive Decision Engine already gathers and, based on
    a fixed rule set, returns a pre‑constructed ``CryptoExecutionProfile``.
    """

    @staticmethod
    def select(
        classification: SecretClassification | None = None,
        risk: RiskProfile | None = None,
        policy: SecurityPolicy | None = None,
        metadata: Mapping[str, Any] | None = None,
    ) -> CryptoExecutionProfile:
        """Return the most appropriate profile from the catalog.

        Parameters
        ----------
        classification:
            Optional secret classification – currently not used by the selector.
        risk:
            Optional :class:`RiskProfile` whose ``level`` influences the choice.
        policy:
            Optional :class:`SecurityPolicy` that can force a post‑quantum or
            hybrid profile.
        metadata:
            Optional dictionary of additional request metadata – currently not
            consulted by the selector.
        """
        # Policy‑driven overrides (highest priority).
        if policy:
            # Rule 1 – explicit post‑quantum readiness requirement.
            if getattr(policy, "post_quantum_ready_required", False):
                return CRYPTO_PROFILES["PQC_READY"]
            # Rule 2 – hybrid encryption requirement.
            if getattr(policy, "hybrid_encryption_allowed", False):
                return CRYPTO_PROFILES["HYBRID_AES_MLKEM"]

        # Risk‑driven selection (next priority).
        if risk:
            level = getattr(risk, "level", None)
            # The RiskLevel enum values are lower‑case strings ("low", "medium",
            # "high", "critical").
            if level and level.value in {"critical", "high"}:
                return CRYPTO_PROFILES["HIGH_SECURITY_AES"]
            # Medium or low (or any other) defaults to standard.
            return CRYPTO_PROFILES["STANDARD_AES"]

        # No risk profile – fall back to the default standard profile.
        return CRYPTO_PROFILES["STANDARD_AES"]
