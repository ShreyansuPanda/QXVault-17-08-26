'''Report models and builder for the Secret Intelligence Engine (SIE).'''
from __future__ import annotations
from dataclasses import asdict

import dataclasses
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .fingerprint import SecretFingerprint
    from .encoding import EncodingAnalysis
    from .entropy import EntropyAnalysis
    from .quality import QualityAnalysis
    from .validation_models import ValidationAnalysis
    from .leakage import LeakageAnalysis
    from .recommendations import RecommendationAnalysis
    from .confidence import ConfidenceScores
    from .explainability import Explanation
    from .metadata import MetadataAnalysis

# Runtime fallbacks – Any to avoid import cycles.
SecretFingerprint = Any
EncodingAnalysis = Any
EntropyAnalysis = Any
QualityAnalysis = Any
ValidationAnalysis = Any
LeakageAnalysis = Any
RecommendationAnalysis = Any
ConfidenceScores = Any
Explanation = Any
MetadataAnalysis = Any


@dataclass(frozen=True)
class ReportMetadata:
    report_version: str
    engine_version: str
    generated_at: datetime
    analysis_count: int
    failed_sections: List[str] = field(default_factory=list)
    execution_time_ms: float = 0.0
    engine_timings: Dict[str, float] = field(default_factory=dict)
    environment: Optional[str] = None


@dataclass(frozen=True)
class SecretIntelligenceReport:
    fingerprint: Optional[SecretFingerprint] = None
    encoding: Optional[EncodingAnalysis] = None
    entropy: Optional[EntropyAnalysis] = None
    quality: Optional[QualityAnalysis] = None
    validation: Optional[ValidationAnalysis] = None
    leakage: Optional[LeakageAnalysis] = None
    recommendations: Optional[RecommendationAnalysis] = None
    confidence: Optional[ConfidenceScores] = None
    explanation: Optional[Explanation] = None
    metadata: ReportMetadata = field(default_factory=lambda: ReportMetadata(
        report_version="",
        engine_version="",
        generated_at=datetime.utcnow(),
        analysis_count=0,
    ))

    @property
    def overall_summary(self) -> str:
        engine_count = sum(
            1 for x in [
                self.fingerprint, self.encoding, self.entropy, self.quality,
                self.validation, self.leakage, self.recommendations,
                self.confidence, self.explanation,
            ] if x is not None
        )
        rec_count = len(self.recommendations.recommendations) if self.recommendations else 0
        return f"Secret analyzed using {engine_count} intelligence engines. {rec_count} recommendation{'s' if rec_count != 1 else ''} generated."

    def to_dict(self) -> Dict[str, Any]:
        def _serialize(obj):
            if isinstance(obj, datetime):
                return obj.isoformat() + "Z"
            if dataclasses.is_dataclass(obj):
                return asdict(obj)
            if isinstance(obj, list):
                return [_serialize(i) for i in obj]
            if isinstance(obj, dict):
                return {k: _serialize(v) for k, v in obj.items()}
            return obj
        return _serialize(self)


class IntelligenceReportBuilder:
    """Creates :class:`SecretIntelligenceReport` from engine results."""

    def _build_fingerprint(self, fingerprint: Optional[SecretFingerprint]) -> Optional[SecretFingerprint]:
        return fingerprint

    def _build_encoding(self, encoding: Optional[EncodingAnalysis]) -> Optional[EncodingAnalysis]:
        return encoding

    def _build_entropy(self, entropy: Optional[EntropyAnalysis]) -> Optional[EntropyAnalysis]:
        return entropy

    def _build_quality(self, quality: Optional[QualityAnalysis]) -> Optional[QualityAnalysis]:
        return quality

    def _build_validation(self, validation: Optional[ValidationAnalysis]) -> Optional[ValidationAnalysis]:
        return validation

    def _build_leakage(self, leakage: Optional[LeakageAnalysis]) -> Optional[LeakageAnalysis]:
        return leakage

    def _build_recommendations(self, recommendations: Optional[RecommendationAnalysis]) -> Optional[RecommendationAnalysis]:
        return recommendations

    def _build_confidence(self, confidence: Optional[ConfidenceScores]) -> Optional[ConfidenceScores]:
        return confidence

    def _build_explainability(self, explanation: Optional[Explanation]) -> Optional[Explanation]:
        return explanation

    def _build_metadata(self, metadata: Optional[ReportMetadata]) -> ReportMetadata:
        return metadata or ReportMetadata(
            report_version="",
            engine_version="",
            generated_at=datetime.utcnow(),
            analysis_count=0,
        )

    def build(
        self,
        fingerprint: Optional[SecretFingerprint] = None,
        encoding: Optional[EncodingAnalysis] = None,
        entropy: Optional[EntropyAnalysis] = None,
        quality: Optional[QualityAnalysis] = None,
        validation: Optional[ValidationAnalysis] = None,
        leakage: Optional[LeakageAnalysis] = None,
        recommendations: Optional[RecommendationAnalysis] = None,
        confidence: Optional[ConfidenceScores] = None,
        explanation: Optional[Explanation] = None,
        metadata: Optional[ReportMetadata] = None,
    ) -> SecretIntelligenceReport:
        return SecretIntelligenceReport(
            fingerprint=self._build_fingerprint(fingerprint),
            encoding=self._build_encoding(encoding),
            entropy=self._build_entropy(entropy),
            quality=self._build_quality(quality),
            validation=self._build_validation(validation),
            leakage=self._build_leakage(leakage),
            recommendations=self._build_recommendations(recommendations),
            confidence=self._build_confidence(confidence),
            explanation=self._build_explainability(explanation),
            metadata=self._build_metadata(metadata),
        )