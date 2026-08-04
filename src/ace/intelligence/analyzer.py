'''Orchestrator for the Secret Intelligence Engine (SIE).

The Analyzer combines all analysis engines and returns a comprehensive
SecretIntelligenceReport via the IntelligenceReportBuilder.
'''

from __future__ import annotations

import time
from datetime import datetime
from typing import Optional, Dict, List

# Engine imports
from .fingerprint import FingerprintEngine
from .entropy import EntropyEngine
from .encoding import EncodingEngine, EncodingAnalysis
from .quality import QualityEngine
from .validator import ValidatorEngine
from .leakage import LeakageEngine
from .confidence import ConfidenceEngine
from .explainability import ExplainabilityEngine
from .recommendations import RecommendationEngine
from .metadata import MetadataEngine

# Report imports
from .report import (
    ReportMetadata,
    SecretIntelligenceReport,
    IntelligenceReportBuilder,
)


class Analyzer:
    """Stateless orchestrator.

    The Analyzer executes each intelligence engine in the correct order,
    collects their outputs, builds report metadata, and returns a complete
    SecretIntelligenceReport.
    """

    def __init__(self) -> None:
        self.fingerprint_engine = FingerprintEngine()
        self.encoding_engine = EncodingEngine()
        self.entropy_engine = EntropyEngine()
        self.quality_engine = QualityEngine()
        self.validator_engine = ValidatorEngine()
        self.leakage_engine = LeakageEngine()
        self.metadata_engine = MetadataEngine()
        self.confidence_engine = ConfidenceEngine()
        self.explainability_engine = ExplainabilityEngine()
        self.recommendation_engine = RecommendationEngine()
        self.report_builder = IntelligenceReportBuilder()

    @staticmethod
    def _normalise(secret: str) -> str:
        """Normalize incoming secret."""
        return secret.strip()

    @staticmethod
    def _safe_execute(func, *args):
        """Execute an engine safely.

        Returns:
            (result, error)

        If execution succeeds:
            (result, None)

        If execution fails:
            (None, str(error))
        """
        try:
            return func(*args), None
        except Exception as exc:
            return None, str(exc)

    def analyze(
        self,
        secret: str,
        name: str = "",
        labels: Optional[Dict[str, str]] = None,
    ) -> SecretIntelligenceReport:

        start = time.perf_counter()

        secret_norm = self._normalise(secret)
        failures: List[str] = []

        # ------------------------------------------------------------------
        # Fingerprint
        # ------------------------------------------------------------------
        fingerprint, err = self._safe_execute(
            self.fingerprint_engine.detect,
            secret_norm,
        )
        if err:
            failures.append("fingerprint")
            fingerprint = None

        # ------------------------------------------------------------------
        # Encoding
        # ------------------------------------------------------------------
        if fingerprint and getattr(fingerprint, "provider", None):
            encoding, err = self._safe_execute(
                self.encoding_engine.detect,
                secret_norm,
            )
            if err:
                failures.append("encoding")
                encoding = None
        else:
            encoding = EncodingAnalysis(
                encoding=None,
                confidence=0.0,
            )

        # ------------------------------------------------------------------
        # Entropy
        # ------------------------------------------------------------------
        entropy, err = self._safe_execute(
            self.entropy_engine.analyze,
            secret_norm,
        )
        if err:
            failures.append("entropy")
            entropy = None

        # ------------------------------------------------------------------
        # Quality
        # ------------------------------------------------------------------
        quality, err = self._safe_execute(
            self.quality_engine.analyze,
            secret_norm,
        )
        if err:
            failures.append("quality")
            quality = None

        # ------------------------------------------------------------------
        # Validation
        # ------------------------------------------------------------------
        validation, err = self._safe_execute(
            self.validator_engine.analyze,
            secret_norm,
            fingerprint,
        )
        if err:
            failures.append("validation")
            validation = None

        # ------------------------------------------------------------------
        # Leakage
        # ------------------------------------------------------------------
        leakage, err = self._safe_execute(
            self.leakage_engine.analyze,
            secret_norm,
        )
        if err:
            failures.append("leakage")
            leakage = None

        # ------------------------------------------------------------------
        # Metadata
        # ------------------------------------------------------------------
        metadata_analysis, err = self._safe_execute(
            self.metadata_engine.analyze,
            name,
            labels,
        )
        if err:
            failures.append("metadata")
            metadata_analysis = None

        # ------------------------------------------------------------------
        # Confidence
        # ------------------------------------------------------------------
        confidence, err = self._safe_execute(
            self.confidence_engine.analyze,   # <-- FIXED
            fingerprint,
            encoding,
            entropy,
            metadata_analysis,
        )
        if err:
            failures.append("confidence")
            confidence = None

        # ------------------------------------------------------------------
        # Explainability
        # ------------------------------------------------------------------
        explanation, err = self._safe_execute(
            self.explainability_engine.explain,
            fingerprint,
            encoding,
            entropy,
            metadata_analysis,
            leakage,
            validation,
            quality,
        )
        if err:
            failures.append("explainability")
            explanation = None

        # ------------------------------------------------------------------
        # Recommendations
        # ------------------------------------------------------------------
        recommendations, err = self._safe_execute(
            self.recommendation_engine.generate,
            fingerprint,
            encoding,
            entropy,
            metadata_analysis,
            leakage,
            validation,
            quality,
        )
        if err:
            failures.append("recommendation")
            recommendations = None

        # ------------------------------------------------------------------
        # Report metadata
        # ------------------------------------------------------------------
        analysis_count = sum(
            x is not None
            for x in [
                fingerprint,
                encoding,
                entropy,
                quality,
                validation,
                leakage,
                metadata_analysis,
                confidence,
                explanation,
                recommendations,
            ]
        )

        execution_time_ms = (time.perf_counter() - start) * 1000

        report_metadata = ReportMetadata(
            report_version="1.0",
            engine_version="1.0",
            generated_at=datetime.utcnow(),
            analysis_count=analysis_count,
            failed_sections=failures,
            execution_time_ms=execution_time_ms,
            engine_timings={},
            environment="Production"
            if "prod" in name.lower()
            else None,
        )

        # ------------------------------------------------------------------
        # Build final report
        # ------------------------------------------------------------------
        return self.report_builder.build(
            fingerprint=fingerprint,
            encoding=encoding,
            entropy=entropy,
            quality=quality,
            validation=validation,
            leakage=leakage,
            recommendations=recommendations,
            confidence=confidence,
            explanation=explanation,
            metadata=report_metadata,
        )