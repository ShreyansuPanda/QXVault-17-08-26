"""Policy decision model.

A lightweight immutable container that captures the high‑level security
requirements derived from a :class:`ace.models.SecurityPolicy`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class PolicyDecision:
    """Result of the policy engine suitable for the crypto selector.

    * ``confidentiality`` – whether confidentiality must be protected.
    * ``integrity`` – whether integrity verification is required.
    * ``availability`` – whether high availability is mandated.
    * ``audit_level`` – a free‑form description of audit requirements.
    * ``rotation_days`` – number of days after which the key should be rotated.
    * ``pqc_required`` – flag indicating post‑quantum crypto requirement.
    """

    confidentiality: bool
    integrity: bool
    availability: bool
    audit_level: str
    rotation_days: Optional[int]
    pqc_required: bool