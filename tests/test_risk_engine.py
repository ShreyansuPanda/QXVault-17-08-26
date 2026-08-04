"""Tests for the Risk Intelligence Engine.

Covers orchestration, classification, threat analysis, factor evaluation,
scoring, and profile construction.
"""

from __future__ import annotations

import pytest
from datetime import datetime

from ace.models import Secret, SecretType, Operation, ExecutionContext, SecretMetadata, PipelineStage, ProcessingState
from ace.stages.risk_analyzer import RiskAnalyzer


def make_secret(**overrides) -> Secret:
    base = {
        "identifier": "sec-001",
        "name": "API Key",
        "value": "key123",
        "secret_type": SecretType.API_KEY,
        "description": None,
        "metadata_reference": None,
        "labels": {"env": "production", "team": "devops"},
        "creation_time": datetime.utcnow(),
        "expiration_time": None,
        "owner": "owner",
    }
    base.update(overrides)
    return Secret(**base)


def make_context(secret: Secret) -> ExecutionContext:
    from ace.models import Request
    request = Request(
        request_id="req-1",
        operation=Operation.ENCRYPT,
        timestamp=datetime.utcnow(),
        user_id="system",
        project_id="system",
        correlation_id="corr-1",
    )
    metadata = SecretMetadata(environment="production")
    return ExecutionContext(
        request=request,
        secret=secret,
        metadata=metadata,
        context_id="ctx-1",
        pipeline_stage=PipelineStage.INGESTION,
        processing_state=ProcessingState.PENDING,
        start_time=datetime.utcnow(),
        end_time=None,
    )


def test_classification_preserves_type() -> None:
    secret = make_secret(secret_type=SecretType.PASSWORD)
    analyzer = RiskAnalyzer()
    classification = analyzer._engine.classifier.classify(secret)
    assert classification == "PASSWORD"


def test_classification_unknown() -> None:
    secret = make_secret(secret_type=SecretType.UNKNOWN)
    analyzer = RiskAnalyzer()
    classification = analyzer._engine.classifier.classify(secret)
    assert classification == "UNKNOWN"


def test_threat_analysis_tags() -> None:
    secret = make_secret(labels={"env": "development", "public": "true"})
    ctx = make_context(secret)
    analyzer = RiskAnalyzer()
    threat = analyzer._engine.threat_analyzer.analyze(ctx)
    assert "development" in threat.tags
    assert "true" in threat.tags
    assert len(threat.tags) >= 2


def test_factor_evaluation_counts() -> None:
    secret = make_secret(secret_type=SecretType.PRIVATE_KEY)
    ctx = make_context(secret)
    evaluator = RiskAnalyzer()._engine.factor_evaluator
    results = evaluator.evaluate(secret, ctx)
    assert len(results) == len(evaluator.evaluate(secret, ctx))
    # Ensure each result has a factor with a weight > 0
    for res in results:
        assert res.factor.weight > 0
        assert 0.0 <= res.normalized_value <= 1.0


def test_scoring_and_level() -> None:
    secret = make_secret(secret_type=SecretType.PRIVATE_KEY)
    ctx = make_context(secret)
    analyzer = RiskAnalyzer()
    enriched = analyzer.execute(ctx)
    assert enriched.risk_profile is not None
    rp = enriched.risk_profile
    assert rp.score.value >= 0 and rp.score.value <= 100
    assert rp.level in {"low", "medium", "high", "critical"}
    assert rp.confidence == "high"


def test_full_pipeline_integration(monkeypatch) -> None:
    """Run the full ACE pipeline and verify the risk profile is attached.
    """
    from ace.engine import AdaptiveCryptographyEngine
    # Use a simple secret
    secret = make_secret()
    engine = AdaptiveCryptographyEngine()
    ctx = engine.execute(secret, Operation.ENCRYPT)
    # After full pipeline, risk_profile should be present
    assert ctx.risk_profile is not None
