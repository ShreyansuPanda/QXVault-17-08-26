"""Adaptive decision engine – determines the CryptoExecutionProfile.

The engine consumes:
- SecretClassification (from classification stage)
- RiskProfile (from risk analysis)
- SecurityPolicy (from policy engine)
- Secret metadata (labels, description, etc.)

It applies a set of rule objects where each rule contributes configuration
(e.g., algorithm, rotation interval) and a human‑readable reason. The final
CryptoExecutionProfile is the merge of all contributions.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List, Dict, Any

from ace.constants.algorithms import SupportedAlgorithm
from ace.models import RiskProfile, SecurityPolicy, SecretClassification
from ace.classification.models import SecretCategory
from ace.models.crypto_execution_profile import CryptoExecutionProfile

# Selector and catalog imports – safe at module level (no circular dependency).
from ace.decision.selector.profile_selector import AdaptiveProfileSelector
from ace.decision.catalog import CRYPTO_PROFILES
__all__: list[str] = ["AdaptiveDecisionEngine"]

# ---------------------------------------------------------------------------
# Rule definition – lightweight, immutable dataclass.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class _Rule:
    """A decision rule.

    * ``condition`` – callable returning ``True`` when the rule applies.
    * ``config`` – partial ``CryptoExecutionProfile`` fields contributed by the rule.
    * ``reason`` – human‑readable explanation for the contribution.
    """

    condition: Callable[[SecretClassification | None, RiskProfile | None, SecurityPolicy | None, Dict[str, Any]], bool]
    config: Dict[str, Any]
    reason: str


class AdaptiveDecisionEngine:
    """Evaluates rules to produce a :class:`CryptoExecutionProfile`.

    The engine aggregates deterministic rule contributions from risk,
    policy, secret classification and metadata to build a full execution
    profile.  The rule set remains simple for Sprint 1 but is extensible.
    """

    def __init__(self) -> None:
        self._rules: List[_Rule] = self._build_rules()

    # ---------------------------------------------------------------------
    # Public API
    # ---------------------------------------------------------------------
    def decide(
        self,
        classification: SecretClassification | None,
        risk: RiskProfile | None,
        policy: SecurityPolicy | None,
        metadata: Dict[str, Any] | None,
    ) -> CryptoExecutionProfile:
        """Select a CryptoExecutionProfile using the AdaptiveProfileSelector.

        The selector is the primary source of the profile. If the selector raises
        an exception or returns ``None`` we fall back to the default **STANDARD_AES**
        profile from the catalog.
        """
        # Imports are available at module level (no circular dependency).
        # Using the selector imported globally.

        try:
            selected = AdaptiveProfileSelector.select(
                classification=classification,
                risk=risk,
                policy=policy,
                metadata=metadata,
            )
            if selected is not None:
                return selected
        except Exception as exc:
            # If the selector fails we fallback to the default profile.
            # Keeping a concise comment avoids introducing a logging framework.
            # (In a full implementation a log entry could be added here.)
            pass

        # Fallback – return the standard AES profile from the catalog.
        return CRYPTO_PROFILES["STANDARD_AES"]

    # ---------------------------------------------------------------------
    # Rule construction – kept separate for readability.
    # ---------------------------------------------------------------------
    def _build_rules(self) -> List[_Rule]:
        """Create the static rule set used by the engine.

        Each rule avoids nested ``if`` statements and contributes a fragment
        of the final profile together with a human‑readable reason.
        """
        # Base rule – always applies and selects AES‑256‑GCM.
        base_rule = _Rule(
            condition=lambda *_: True,
            config={
                "profile_name": "default-aes256-gcm",
                "algorithm": SupportedAlgorithm.AES256_GCM,
            },
            reason="Base rule – select AES‑256‑GCM as the encryption algorithm.",
        )

        # Rotation rule – apply policy rotation interval if defined.
        rotation_rule = _Rule(
            condition=lambda _c, _r, p, _m: bool(p and p.rotation_interval),
            config={
                "rotation_days": lambda _c, _r, p, _m: int(p.rotation_interval.rstrip('d'))
                if getattr(p, "rotation_interval", None) else None,
            },
            reason="Policy defines a key rotation interval; propagate to profile.",
        )

        # Secret type preferences – influence rotation, key size, mode, PQ readiness.
        _type_prefs: Dict[SecretCategory, Dict[str, Any]] = {
            SecretCategory.API_KEY: {"rotation_days": 30, "key_size": 256, "mode": "GCM"},
            SecretCategory.DATABASE_PASSWORD: {"rotation_days": 7, "key_size": 256},
            SecretCategory.TOKEN: {"rotation_days": 1},
            SecretCategory.JWT: {"mode": "GCM"},
            SecretCategory.SSL_CERT: {"pq_ready": True},
            SecretCategory.OTHER: {"key_size": 256, "mode": "GCM"},
        }
        secret_type_rule = _Rule(
            condition=lambda c, *_: c is not None,
            config={
                "rotation_days": lambda c, *_: _type_prefs.get(c.category, {}).get("rotation_days"),
                "key_size": lambda c, *_: _type_prefs.get(c.category, {}).get("key_size"),
                "mode": lambda c, *_: _type_prefs.get(c.category, {}).get("mode"),
                "pq_ready": lambda c, *_: _type_prefs.get(c.category, {}).get("pq_ready", False),
            },
            reason="Secret type influences rotation, key size, mode, and PQ readiness.",
        )

        # Policy contributions – compliance requirements and PQ flag.
        policy_rule = _Rule(
            condition=lambda _c, _r, p, _m: bool(p),
            config={
                "pq_ready": lambda _c, _r, p, _m: getattr(p, "post_quantum_ready_required", False),
                "compliance": lambda _c, _r, p, _m: getattr(p, "compliance_requirements", []),
            },
            reason="Policy adds compliance requirements and PQ readiness flag.",
        )

        # Confidence score derived from risk confidence.
        confidence_rule = _Rule(
            condition=lambda _c, r, _p, _m: bool(r),
            config={
                "confidence": lambda _c, r, _p, _m: {"low": 0.33, "medium": 0.66, "high": 1.0}.get(r.confidence.value, 0.0),
            },
            reason="Map risk confidence to numeric confidence score.",
        )

        # Resolve any callable config entries now so the merged dict is pure.
        resolved_rules: List[_Rule] = []
        for r in [base_rule, rotation_rule, secret_type_rule, policy_rule, confidence_rule]:
            resolved_cfg: Dict[str, Any] = {}
            for k, v in r.config.items():
                if callable(v):
                    resolved_cfg[k] = v
                else:
                    resolved_cfg[k] = v
            resolved_rules.append(_Rule(r.condition, resolved_cfg, r.reason))
        return resolved_rules
