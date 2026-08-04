"""Policy decision extraction stage.

Converts the ``SecurityPolicy`` produced by the PolicyEngine into a
lightweight :class:`ace.models.policy_decision.PolicyDecision` that is later
consumed by the Adaptive Crypto Selector.
"""

from __future__ import annotations

from ace.models import ExecutionContext, PolicyDecision
from ace.interfaces.pipeline_stage import PipelineStage

__all__: list[str] = ["PolicyDecisionStage"]


class PolicyDecisionStage:
    """Extract a :class:`PolicyDecision` from the context's ``security_policy``.
    """

    def execute(self, context: ExecutionContext) -> ExecutionContext:
        policy = getattr(context, "security_policy", None)
        if policy is None:
            # No policy – nothing to decide; keep context unchanged.
            return context
        decision = PolicyDecision(
            confidentiality=policy.confidentiality_required,
            integrity=policy.integrity_verification_required,
            availability=policy.availability_required,
            audit_level="high" if policy.audit_logging_required else "low",
            rotation_days=int(policy.rotation_interval.rstrip('d')) if policy.rotation_interval else None,
            pqc_required=policy.post_quantum_ready_required,
        )
        return context.model_copy(update={"policy_decision": decision})