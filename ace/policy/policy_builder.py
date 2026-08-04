"""Policy builder – converts a ``PolicyDecision`` into an abstract ``SecurityPolicy``.

The builder contains no business logic; it simply maps fields and applies defaults.
"""

from __future__ import annotations

from ace.models.security_policy import SecurityPolicy, SecurityLevel
from .defaults import (
    DEFAULT_ENCRYPTION_REQUIRED,
    DEFAULT_MINIMUM_SECURITY_LEVEL,
    DEFAULT_INTEGRITY_VERIFICATION_REQUIRED,
    DEFAULT_CONFIDENTIALITY_REQUIRED,
    DEFAULT_AVAILABILITY_REQUIRED,
    DEFAULT_AUTHENTICATION_REQUIRED,
    DEFAULT_AUDIT_LOGGING_REQUIRED,
    DEFAULT_TAMPER_DETECTION_REQUIRED,
    DEFAULT_POST_QUANTUM_READY_REQUIRED,
    DEFAULT_HYBRID_ENCRYPTION_ALLOWED,
    DEFAULT_KEY_ROTATION_ENABLED,
    DEFAULT_ROTATION_INTERVAL,
    DEFAULT_MIGRATION_ALLOWED,
    DEFAULT_VERSIONING_REQUIRED,
    DEFAULT_COMPLIANCE_REQUIREMENTS,
    DEFAULT_STORAGE_ISOLATION_REQUIRED,
    DEFAULT_HARDWARE_PROTECTION_PREFERRED,
    DEFAULT_KEY_ESCROW_ALLOWED,
    DEFAULT_MULTI_PARTY_APPROVAL_REQUIRED,
    DEFAULT_DISASTER_RECOVERY_REQUIRED,
    DEFAULT_BUSINESS_CRITICALITY,
    DEFAULT_OPERATIONAL_CONSTRAINTS,
)
from .models import PolicyDecision, PolicyRequirement

__all__: list[str] = ["PolicyBuilder"]


class PolicyBuilder:
    """Create a ``SecurityPolicy`` from a ``PolicyDecision``.
    """

    def build(self, decision: PolicyDecision) -> SecurityPolicy:
        """Map the (merged) requirement to a full ``SecurityPolicy``.
        """
        # If no requirements, return defaults.
        if not decision.requirements:
            return SecurityPolicy(
                encryption_required=DEFAULT_ENCRYPTION_REQUIRED,
                minimum_security_level=DEFAULT_MINIMUM_SECURITY_LEVEL,
                integrity_verification_required=DEFAULT_INTEGRITY_VERIFICATION_REQUIRED,
                confidentiality_required=DEFAULT_CONFIDENTIALITY_REQUIRED,
                availability_required=DEFAULT_AVAILABILITY_REQUIRED,
                authentication_required=DEFAULT_AUTHENTICATION_REQUIRED,
                audit_logging_required=DEFAULT_AUDIT_LOGGING_REQUIRED,
                tamper_detection_required=DEFAULT_TAMPER_DETECTION_REQUIRED,
                post_quantum_ready_required=DEFAULT_POST_QUANTUM_READY_REQUIRED,
                hybrid_encryption_allowed=DEFAULT_HYBRID_ENCRYPTION_ALLOWED,
                key_rotation_enabled=DEFAULT_KEY_ROTATION_ENABLED,
                rotation_interval=DEFAULT_ROTATION_INTERVAL,
                migration_allowed=DEFAULT_MIGRATION_ALLOWED,
                versioning_required=DEFAULT_VERSIONING_REQUIRED,
                compliance_requirements=DEFAULT_COMPLIANCE_REQUIREMENTS,
                storage_isolation_required=DEFAULT_STORAGE_ISOLATION_REQUIRED,
                hardware_protection_preferred=DEFAULT_HARDWARE_PROTECTION_PREFERRED,
                key_escrow_allowed=DEFAULT_KEY_ESCROW_ALLOWED,
                multi_party_approval_required=DEFAULT_MULTI_PARTY_APPROVAL_REQUIRED,
                disaster_recovery_required=DEFAULT_DISASTER_RECOVERY_REQUIRED,
                business_criticality=DEFAULT_BUSINESS_CRITICALITY,
                operational_constraints=DEFAULT_OPERATIONAL_CONSTRAINTS,
            )
        # Use the first (merged) requirement – evaluator guarantees at most one.
        req: PolicyRequirement = decision.requirements[0]
        return SecurityPolicy(
            encryption_required=req.encryption_required,
            minimum_security_level=DEFAULT_MINIMUM_SECURITY_LEVEL,
            integrity_verification_required=req.integrity_verification_required,
            confidentiality_required=req.encryption_required,
            availability_required=False,
            authentication_required=False,
            audit_logging_required=req.audit_logging_required,
            tamper_detection_required=False,
            post_quantum_ready_required=req.post_quantum_ready_required,
            hybrid_encryption_allowed=req.hybrid_encryption_allowed,
            key_rotation_enabled=req.encryption_required,
            rotation_interval=req.rotation_interval,
            migration_allowed=False,
            versioning_required=False,
            compliance_requirements=DEFAULT_COMPLIANCE_REQUIREMENTS,
            storage_isolation_required=False,
            hardware_protection_preferred=False,
            key_escrow_allowed=False,
            multi_party_approval_required=False,
            disaster_recovery_required=False,
            business_criticality=DEFAULT_BUSINESS_CRITICALITY,
            operational_constraints=DEFAULT_OPERATIONAL_CONSTRAINTS,
        )
