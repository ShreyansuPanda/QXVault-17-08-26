'''Confidence aggregation engine.
Combines per-engine confidence scores into an overall assessment using
project-defined weights. Treats each engine's output as authoritative.
'''

from __future__ import annotations

from .constants import WEIGHTS
from .types import (
    SecretFingerprint,
    EncodingAnalysis,
    EntropyAnalysis,
    MetadataAnalysis,
    ConfidenceScores,
)


class ConfidenceEngine:
    """Aggregates confidence from completed analysis engines.
    Does not recompute engine confidences; only combines them.
    """

    @staticmethod
    def _entropy_confidence(entropy: EntropyAnalysis) -> float:
        """Derive confidence from entropy analysis output.
        Uses the engine's own weak flag and entropy value.
        """
        if entropy.weak:
            return 0.3
        if entropy.entropy >= 4.5:
            return 1.0
        if entropy.entropy >= 3.5:
            return 0.7
        return 0.4

    @staticmethod
    def _metadata_confidence(metadata: MetadataAnalysis) -> float:
        """Derive confidence from metadata completeness.
        More context = higher confidence in contextual assessment.
        """
        score = 0.0
        if metadata.environment and metadata.environment != "Unknown":
            score += 0.25
        if metadata.business_domain and metadata.business_domain != "General":
            score += 0.25
        if metadata.compliance_tags:
            score += 0.25
        if metadata.rotation_recommendation:
            score += 0.25
        return score

    @staticmethod
    def _agreement_bonus(
        fingerprint: SecretFingerprint,
        encoding: EncodingAnalysis,
        entropy: EntropyAnalysis,
    ) -> float:
        """Small bonus when engines agree on secret characteristics.
        No penalty for disagreement; only reward for consistency.
        """
        bonus = 0.0
        if fingerprint.provider and encoding.encoding:
            provider = fingerprint.provider.lower()
            enc = encoding.encoding.lower()
            if ("aws" in provider and enc in {"base64", "hex"}) or \
               ("github" in provider and enc in {"base64", "jwt"}) or \
               ("jwt" in enc and fingerprint.credential_type):
                bonus += 0.05
        if fingerprint.confidence > 0.7 and entropy.entropy > 4.0:
            bonus += 0.03
        return min(bonus, 0.1)

    def analyze(
        self,
        fingerprint: SecretFingerprint,
        encoding: EncodingAnalysis,
        entropy: EntropyAnalysis,
        metadata: MetadataAnalysis,
    ) -> ConfidenceScores:
        fp_conf = fingerprint.confidence
        enc_conf = encoding.confidence
        ent_conf = self._entropy_confidence(entropy)
        meta_conf = self._metadata_confidence(metadata)

        overall = (
            fp_conf * WEIGHTS["fingerprint"]
            + enc_conf * WEIGHTS["encoding"]
            + ent_conf * WEIGHTS["entropy"]
            + meta_conf * WEIGHTS["metadata"]
        )

        overall = min(1.0, overall + self._agreement_bonus(fingerprint, encoding, entropy))

        return ConfidenceScores(
            fingerprint=fp_conf,
            encoding=enc_conf,
            entropy=ent_conf,
            metadata=meta_conf,
            overall=overall,
        )