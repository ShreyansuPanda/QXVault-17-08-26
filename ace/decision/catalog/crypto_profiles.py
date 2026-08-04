"""Static catalog of cryptographic execution profiles.

Each entry is a fully‑populated :class:`ace.models.CryptoExecutionProfile`
representing a concrete encryption strategy.  The catalog is deliberately
light‑weight – it only contains data and reuses existing enums and the
``CryptoExecutionProfile`` model defined in ``ace.models``.
"""

from __future__ import annotations

from typing import Dict

from ace.constants.algorithms import SupportedAlgorithm
from ace.models.crypto_execution_profile import CryptoExecutionProfile

# ---------------------------------------------------------------------------
# Helper to create a profile with sensible defaults for common fields.
# ---------------------------------------------------------------------------

def _profile(
    *,
    profile_name: str,
    algorithm: SupportedAlgorithm,
    secondary_algorithm: SupportedAlgorithm | None = None,
    key_size: int = 256,
    mode: str = "GCM",
    rotation_days: int | None = None,
    pq_ready: bool = False,
    key_management_strategy: str | None = None,
    compliance: list[str] | None = None,
    decision_summary: str | None = None,
) -> CryptoExecutionProfile:
    """Factory for immutable profile objects.

    The function exists only to keep the catalog definitions concise – it does
    not add any behaviour beyond the ordinary ``CryptoExecutionProfile``
    construction.
    """
    return CryptoExecutionProfile(
        profile_name=profile_name,
        algorithm=algorithm,
        secondary_algorithm=secondary_algorithm,
        key_size=key_size,
        mode=mode,
        rotation_days=rotation_days,
        pq_ready=pq_ready,
        confidence=1.0,
        compliance=compliance or [],
        reasons=[],
        summary=decision_summary or "",
        key_management_strategy=key_management_strategy,
        decision_summary=decision_summary,
        decision_reasons=[],
        compliance_profiles=compliance or [],
        confidence_score=None,
    )

# ---------------------------------------------------------------------------
# Defined profiles
# ---------------------------------------------------------------------------

# 1. STANDARD_AES – General purpose AES‑256‑GCM.
STANDARD_AES = _profile(
    profile_name="standard_aes",
    algorithm=SupportedAlgorithm.AES256_GCM,
    key_management_strategy="AES",
    decision_summary="Standard AES‑256‑GCM encryption for general application secrets.",
)

# 2. HIGH_SECURITY_AES – More aggressive rotation for sensitive data.
HIGH_SECURITY_AES = _profile(
    profile_name="high_security_aes",
    algorithm=SupportedAlgorithm.AES256_GCM,
    rotation_days=30,  # 30‑day rotation recommendation.
    key_management_strategy="AES",
    decision_summary="High‑security AES‑256‑GCM with short rotation for production‑grade secrets.",
)

# 3. HYBRID_AES_MLKEM – Hybrid AES + ML‑KEM (post‑quantum ready).
# The project currently uses ``SupportedAlgorithm.KYBER1024`` as the placeholder
# for a post‑quantum key‑encapsulation mechanism.  In this profile AES‑256‑GCM is
# used for bulk data encryption while ML‑KEM provides key encapsulation (key
# establishment) to achieve post‑quantum security.
HYBRID_AES_MLKEM = _profile(
    profile_name="hybrid_aes_mlkem",
    algorithm=SupportedAlgorithm.AES256_GCM,
    secondary_algorithm=SupportedAlgorithm.KYBER1024,
    rotation_days=30,
    pq_ready=True,
    key_management_strategy="HYBRID",
    decision_summary=(
        "Hybrid strategy: AES‑256‑GCM encrypts the secret payload; ML‑KEM (KYBER1024) "
        "provides post‑quantum key encapsulation."
    ),
)
# 4. PQC_READY – Migration‑ready profile using ML‑KEM for key encapsulation.
# Secrets are still encrypted with AES‑256‑GCM (default algorithm) but the key
# management uses a post‑quantum KEM.  This profile signals that the vault is
# prepared for a future transition to full post‑quantum cryptography.
PQC_READY = _profile(
    profile_name="pqc_ready",
    algorithm=SupportedAlgorithm.AES256_GCM,
    secondary_algorithm=SupportedAlgorithm.KYBER1024,
    rotation_days=60,
    pq_ready=True,
    key_management_strategy="PQC",
    decision_summary="Post‑quantum migration profile: AES‑256‑GCM data encryption with ML‑KEM key encapsulation.",
)

# NOTE: Legacy compatible profile removed because the project only supports AES‑256‑GCM.
# Mapping for easy lookup by a symbolic identifier.
CRYPTO_PROFILES: Dict[str, CryptoExecutionProfile] = {
    "STANDARD_AES": STANDARD_AES,
    "HIGH_SECURITY_AES": HIGH_SECURITY_AES,
    "HYBRID_AES_MLKEM": HYBRID_AES_MLKEM,
    "PQC_READY": PQC_READY,
}
