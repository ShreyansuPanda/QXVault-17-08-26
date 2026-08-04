"""Typed policy rules.

Each rule maps a concrete ``RiskLevel`` to a set of declarative security
requirements. No string parsing is performed.
"""

from __future__ import annotations

from ace.risk.models import RiskLevel
from .models import PolicyRequirement, PolicyRule

__all__: list[str] = ["POLICY_RULES"]

# Helper to build a requirement.
def _req(
    encryption: bool,
    post_quantum: bool,
    integrity: bool,
    rotation: str,
    audit: bool,
    hybrid: bool,
) -> PolicyRequirement:
    return PolicyRequirement(
        encryption_required=encryption,
        post_quantum_ready_required=post_quantum,
        integrity_verification_required=integrity,
        rotation_interval=rotation,
        audit_logging_required=audit,
        hybrid_encryption_allowed=hybrid,
    )

# Ordered from most restrictive to least.
POLICY_RULES = [
    PolicyRule(
        risk_level=RiskLevel.CRITICAL,
        requirement=_req(
            encryption=True,
            post_quantum=True,
            integrity=True,
            rotation="1d",
            audit=True,
            hybrid=True,
        ),
    ),
    PolicyRule(
        risk_level=RiskLevel.HIGH,
        requirement=_req(
            encryption=True,
            post_quantum=False,
            integrity=True,
            rotation="7d",
            audit=True,
            hybrid=True,
        ),
    ),
    PolicyRule(
        risk_level=RiskLevel.MEDIUM,
        requirement=_req(
            encryption=True,
            post_quantum=False,
            integrity=False,
            rotation="30d",
            audit=False,
            hybrid=False,
        ),
    ),
    PolicyRule(
        risk_level=RiskLevel.LOW,
        requirement=_req(
            encryption=False,
            post_quantum=False,
            integrity=False,
            rotation="0d",
            audit=False,
            hybrid=False,
        ),
    ),
]
