"""Policy validator – ensures a ``SecurityPolicy`` is internally consistent.

All validation errors raise ``PolicyError``.
"""

from __future__ import annotations

from ace.models.security_policy import SecurityPolicy
from .exceptions import PolicyError

__all__: list[str] = ["PolicyValidator"]


class PolicyValidator:
    """Stateless validator for ``SecurityPolicy`` objects.
    """

    def validate(self, policy: SecurityPolicy) -> None:
        """Raise ``PolicyError`` if any integrity rule is violated.
        """
        errors: list[str] = []
        # Encryption must be enabled for rotation.
        if policy.rotation_interval and policy.rotation_interval != "0d" and not policy.encryption_required:
            errors.append("Rotation interval set but encryption is disabled.")
        # Hybrid encryption requires encryption.
        if policy.hybrid_encryption_allowed and not policy.encryption_required:
            errors.append("Hybrid encryption allowed but encryption is disabled.")
        # Audit logging requires encryption for integrity.
        if policy.audit_logging_required and not policy.integrity_verification_required:
            errors.append("Audit logging requires integrity verification.")
        # Minimum security level cannot be UNKNOWN.
        if policy.minimum_security_level.name == "UNKNOWN":
            errors.append("Minimum security level cannot be UNKNOWN.")
        # Mandatory fields must not be empty/None where required.
        if policy.encryption_required and not policy.minimum_security_level:
            errors.append("Encryption required but minimum_security_level is missing.")
        if errors:
            raise PolicyError("; ".join(errors))
