"""Policy evaluator – merges requirements and resolves conflicts.

Produces a deterministic ``PolicyDecision`` from a list of ``PolicyRequirement``
objects.
"""

from __future__ import annotations

from typing import List

from .models import PolicyDecision, PolicyRequirement

__all__: list[str] = ["PolicyEvaluator"]


def _parse_interval(interval: str) -> int:
    """Parse a rotation interval like ``'30d'`` to an integer number of days.
    Returns 0 for ``'0d'`` or malformed strings.
    """
    try:
        if interval.endswith("d"):
            return int(interval[:-1])
    except Exception:
        pass
    return 0


class PolicyEvaluator:
    """Aggregates multiple ``PolicyRequirement`` objects into a single decision.
    """

    def evaluate(self, requirements: List[PolicyRequirement]) -> PolicyDecision:
        """Merge requirements, applying conflict resolution rules.
        """
        if not requirements:
            # No requirements – return an empty decision (no requirements).
            return PolicyDecision(requirements=[])
        # Resolve booleans by logical OR (True wins).
        encryption = any(r.encryption_required for r in requirements)
        post_quantum = any(r.post_quantum_ready_required for r in requirements)
        integrity = any(r.integrity_verification_required for r in requirements)
        audit = any(r.audit_logging_required for r in requirements)
        hybrid = any(r.hybrid_encryption_allowed for r in requirements)
        # Choose the longest rotation interval.
        intervals = [_parse_interval(r.rotation_interval) for r in requirements]
        max_interval_days = max(intervals)
        rotation_interval = f"{max_interval_days}d" if max_interval_days > 0 else "0d"
        merged = PolicyRequirement(
            encryption_required=encryption,
            post_quantum_ready_required=post_quantum,
            integrity_verification_required=integrity,
            rotation_interval=rotation_interval,
            audit_logging_required=audit,
            hybrid_encryption_allowed=hybrid,
        )
        return PolicyDecision(requirements=[merged])
