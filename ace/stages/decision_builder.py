"""Decision Builder stage – creates an explainability report.

It aggregates classification, risk, policy and the selected cryptographic
configuration into a :class:`ace.models.DecisionReport` which is attached to the
``ExecutionContext`` for later consumption by the API and UI.
"""

from __future__ import annotations

from ace.constants.algorithms import SupportedAlgorithm
from ace.models import ExecutionContext, DecisionReport, CryptoExecutionProfile, SecretClassification, RiskProfile, SecurityPolicy

__all__: list[str] = ["DecisionBuilder"]


class DecisionBuilder:
    """Collects data and produces a :class:`DecisionReport`."""

    def execute(self, ctx: ExecutionContext) -> ExecutionContext:  # noqa: D401
        # Gather optional artefacts – fall back to defaults if missing.
        classification: SecretClassification | None = getattr(ctx, "classification", None)
        risk: RiskProfile | None = getattr(ctx, "risk_profile", None)
        policy: SecurityPolicy | None = getattr(ctx, "security_policy", None)
        profile: CryptoExecutionProfile | None = getattr(ctx, "crypto_execution_profile", None)

        # Derive simple fields.
        selected_policy = getattr(policy, "minimum_security_level", None)
        selected_policy_str = selected_policy.value if selected_policy else "unknown"
        # Primary algorithm is the main algorithm; secondary may be None.
        selected_algorithm = (
            profile.algorithm if profile else SupportedAlgorithm.AES256_GCM
        )
        rotation = profile.rotation_days if profile else None
        # Confidence comes from the profile if present, else fallback mapping.
        confidence = getattr(profile, "confidence", None)
        if confidence is None:
            confidence_map = {"low": 0.33, "medium": 0.66, "high": 1.0}
            confidence = confidence_map.get(
                getattr(risk, "confidence", "low").value if risk else "low", 0.0
            )
        # Concatenate reasons from the execution profile if available.
        reasons = getattr(profile, "reasons", []) or []
        decision_reason = ", ".join(reasons) if reasons else "N/A"
        # Build a richer rationale using available profile fields.
        rationale_parts = [
            f"Classification: {classification.category if classification else 'N/A'}",
            f"Risk level: {risk.level if risk else 'N/A'}",
            f"Policy: {selected_policy_str}",
            f"Algorithm: {selected_algorithm}",
        ]
        if getattr(profile, "key_size", None):
            rationale_parts.append(f"Key size: {profile.key_size} bits")
        if getattr(profile, "mode", None):
            rationale_parts.append(f"Mode: {profile.mode}")
        if getattr(profile, "pq_ready", False):
            rationale_parts.append("Post‑quantum ready: True")
        if rotation:
            rationale_parts.append(f"Rotation: {rotation} days")
        if getattr(profile, "compliance", None):
            comps = ", ".join(profile.compliance)
            rationale_parts.append(f"Compliance: {comps}")
        rationale_parts.append(f"Reasons: {decision_reason}")
        rationale = "; ".join(rationale_parts)

        report = DecisionReport(
            selected_policy=selected_policy_str,
            selected_algorithm=selected_algorithm,
            selected_storage="hashicorp_vault",
            decision_reason=decision_reason,
            confidence=confidence,
            alternative_decisions=[],
            warnings=[],
            rejected_options=[],
            rationale=rationale,
            recommendations=[],
        )
        return ctx.model_copy(update={"decision_report": report})
