"""Static cryptographic profiles used by the Decision Matrix.

Each profile is an instance of :class:`ace.models.CryptoExecutionProfile`
containing the fields that are currently understood by the rest of the
system.  The values reflect the same defaults that the existing
AdaptiveDecisionEngine would produce for the corresponding risk level.
"""

from __future__ import annotations

from ace.constants.algorithms import SupportedAlgorithm
from ace.models.crypto_execution_profile import CryptoExecutionProfile

# ---------------------------------------------------------------------------
# Low‑risk profile – minimal security, default values.
# ---------------------------------------------------------------------------
LOW_RISK_PROFILE = CryptoExecutionProfile(
    profile_name="low-risk",
    algorithm=SupportedAlgorithm.AES256_GCM,
    key_size=256,
    mode="GCM",
    rotation_days=None,
    pq_ready=False,
    confidence=0.33,
    compliance=[],
    reasons=[],
    summary="",
)

# ---------------------------------------------------------------------------
# Medium‑risk profile – slightly higher confidence.
# ---------------------------------------------------------------------------
MEDIUM_RISK_PROFILE = CryptoExecutionProfile(
    profile_name="medium-risk",
    algorithm=SupportedAlgorithm.AES256_GCM,
    key_size=256,
    mode="GCM",
    rotation_days=None,
    pq_ready=False,
    confidence=0.66,
    compliance=[],
    reasons=[],
    summary="",
)

# ---------------------------------------------------------------------------
# High‑risk profile – highest confidence for the current AES‑GCM only set‑up.
# ---------------------------------------------------------------------------
HIGH_RISK_PROFILE = CryptoExecutionProfile(
    profile_name="high-risk",
    algorithm=SupportedAlgorithm.AES256_GCM,
    key_size=256,
    mode="GCM",
    rotation_days=None,
    pq_ready=False,
    confidence=1.0,
    compliance=[],
    reasons=[],
    summary="",
)

# ---------------------------------------------------------------------------
# Critical‑risk profile – same technical settings (AES‑256‑GCM) but marked
# with the highest confidence level.  Future extensions may change the
# algorithm or other attributes.
# ---------------------------------------------------------------------------
CRITICAL_RISK_PROFILE = CryptoExecutionProfile(
    profile_name="critical-risk",
    algorithm=SupportedAlgorithm.AES256_GCM,
    key_size=256,
    mode="GCM",
    rotation_days=None,
    pq_ready=False,
    confidence=1.0,
    compliance=[],
    reasons=[],
    summary="",
)

__all__: list[str] = [
    "LOW_RISK_PROFILE",
    "MEDIUM_RISK_PROFILE",
    "HIGH_RISK_PROFILE",
    "CRITICAL_RISK_PROFILE",
]
