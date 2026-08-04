"""Top‑level package for the Secret Intelligence Engine (SIE).
It provides a single public class :class:`Analyzer` that orchestrates the
intelligence pipeline and returns a strongly‑typed :class:`IntelligenceReport`.
All sub‑modules are deliberately lightweight and independent so they can be
replaced by more sophisticated implementations (e.g. ML models) without
changing the public API.
"""

from .analyzer import Analyzer
from .types import (
    SecretFingerprint,
    EntropyAnalysis,
    EncodingAnalysis,
    MetadataAnalysis,
    FeatureVector,
    ConfidenceScores,
    Explanation,
    IntelligenceReport,
)

__all__ = [
    "Analyzer",
    "SecretFingerprint",
    "EntropyAnalysis",
    "EncodingAnalysis",
    "MetadataAnalysis",
    "FeatureVector",
    "ConfidenceScores",
    "Explanation",
    "IntelligenceReport",
]
