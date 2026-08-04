'''Feature builder – normalises the diverse analysis results into a single
structured vector that downstream ML models can consume.
''' 

from __future__ import annotations

from typing import Optional

from .types import (
    SecretFingerprint,
    EncodingAnalysis,
    EntropyAnalysis,
    MetadataAnalysis,
    FeatureVector,
)

class FeatureBuilder:
    """Stateless builder that merges individual analysis outputs.
    All fields are optional – missing data is represented by ``None`` or empty
    containers.
    """

    @staticmethod
    def build(
        fingerprint: SecretFingerprint,
        encoding: EncodingAnalysis,
        entropy: EntropyAnalysis,
        metadata: MetadataAnalysis,
    ) -> FeatureVector:
        return FeatureVector(
            provider=fingerprint.provider,
            credential_type=fingerprint.credential_type,
            encoding=encoding.encoding,
            entropy=entropy.entropy,
            length=entropy.length,
            environment=metadata.environment,
            business_domain=metadata.business_domain,
            compliance_tags=metadata.compliance_tags,
            rotation_recommendation=metadata.rotation_recommendation,
        )
