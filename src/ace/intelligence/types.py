'''Strongly-typed data models for the Secret Intelligence Engine.
All models are immutable dataclasses – they represent a snapshot of a particular analysis stage.
'''

from __future__ import annotations

import dataclasses
from typing import List, Dict, Optional

# ---------------------------------------------------------------------------
# Core result types
# ---------------------------------------------------------------------------

@dataclasses.dataclass(frozen=True)
class SecretFingerprint:
    provider: Optional[str] = None
    credential_type: Optional[str] = None
    confidence: float = 0.0
    details: Optional[Dict[str, str]] = None

@dataclasses.dataclass(frozen=True)
class EntropyAnalysis:
    entropy: float = 0.0
    length: int = 0
    uppercase_ratio: float = 0.0
    lowercase_ratio: float = 0.0
    digit_ratio: float = 0.0
    symbol_ratio: float = 0.0
    repeated_sequence: bool = False
    weak: bool = False

@dataclasses.dataclass(frozen=True)
class EncodingAnalysis:
    encoding: Optional[str] = None
    confidence: float = 0.0
    decoded_payload: Optional[Dict[str, str]] = None

@dataclasses.dataclass(frozen=True)
class MetadataAnalysis:
    environment: Optional[str] = None
    business_domain: Optional[str] = None
    compliance_tags: List[str] = dataclasses.field(default_factory=list)
    rotation_recommendation: Optional[str] = None
    additional: Optional[Dict[str, str]] = None

# ---------------------------------------------------------------------------
# Aggregated structures
# ---------------------------------------------------------------------------

@dataclasses.dataclass(frozen=True)
class FeatureVector:
    provider: Optional[str] = None
    credential_type: Optional[str] = None
    encoding: Optional[str] = None
    entropy: float = 0.0
    length: int = 0
    environment: Optional[str] = None
    business_domain: Optional[str] = None
    compliance_tags: List[str] = dataclasses.field(default_factory=list)
    rotation_recommendation: Optional[str] = None
    # Additional raw attributes can be added later without breaking schema

@dataclasses.dataclass(frozen=True)
class ConfidenceScores:
    fingerprint: float = 0.0
    encoding: float = 0.0
    entropy: float = 0.0
    metadata: float = 0.0
    overall: float = 0.0

@dataclasses.dataclass(frozen=True)
class Explanation:
    reasons: List[str] = dataclasses.field(default_factory=list)

@dataclasses.dataclass(frozen=True)
class IntelligenceReport:
    fingerprint: SecretFingerprint
    encoding: EncodingAnalysis
    entropy: EntropyAnalysis
    metadata: MetadataAnalysis
    feature_vector: FeatureVector
    confidence: ConfidenceScores
    explanation: Explanation
