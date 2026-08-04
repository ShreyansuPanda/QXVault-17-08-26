"""Convenient re‑export for the Secret Intelligence Engine.
The original implementation lives under ``src/ace/intelligence`` but we expose
it here as ``ace.intelligence`` for straightforward imports.
"""

# Re‑export the public API from the source location.
from src.ace.intelligence import (
    Analyzer,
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
