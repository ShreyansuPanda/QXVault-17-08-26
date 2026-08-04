"""Tests for the Policy Decision Engine after refactor.

Covers typed rules, merging, validation and pipeline integration.
"""

from __future__ import annotations

import pytest
from datetime import datetime

from ace.models import Secret, SecretType, Operation, ExecutionContext, Request, SecurityPolicy, PipelineStage, ProcessingState
from ace.risk.models import RiskLevel, RiskProfile, ThreatProfile, RiskScore, RiskConfidence
from ace.policy.engine import PolicyEngine
from ace.policy.exceptions import PolicyError


def dummy_secret() -> Secret:
    return Secret(
        identifier="sec-001",
        name="Test",
        value="value",
        secret_type=SecretType.API_KEY,
        description=None,
        metadata_reference=None,
        labels={"env": "production"},
        creation_time=datetime.utcnow(),
        expiration_time=None,
        owner="owner",
    )


def make_context(level: RiskLevel) -> ExecutionContext:
    request = Request(
        request_id="req-1",
        operation=Operation.ENCRYPT,
        timestamp=datetime.utcnow(),
        user_id="system",
        project_id="system",
        correlation_id="corr-1",
    )
    # metadata is not needed for policy decisions in this test suite.
    metadata = None  # type: ignore[arg-type]
    # Construct a valid RiskProfile matching the current model.
    risk_profile = RiskProfile(
        classification="API_KEY",
        threat_profile=ThreatProfile(tags=[], description=""),
        factors=[],
        score=RiskScore(value=50),
        level=level,
        confidence=RiskConfidence.MEDIUM,
        recommendations=[],
    )
    return ExecutionContext(
        request=request,
        secret=dummy_secret(),
        metadata=metadata,  # type: ignore[arg-type]
        context_id="ctx-1",
        pipeline_stage=PipelineStage.INGESTION,
        processing_state=ProcessingState.PENDING,
        start_time=datetime.utcnow(),
        end_time=None,
        risk_profile=risk_profile,
    )


def test_rule_matching_critical() -> None:
    ctx = make_context(RiskLevel.CRITICAL)
    engine = PolicyEngine()
    enriched = engine.execute(ctx)
    policy: SecurityPolicy = enriched.security_policy  # type: ignore[assignment]
    assert policy.encryption_required is True
    assert policy.post_quantum_ready_required is True
    assert policy.integrity_verification_required is True
    assert policy.rotation_interval == "1d"
    assert policy.audit_logging_required is True
    assert policy.hybrid_encryption_allowed is True


def test_rule_matching_low() -> None:
    ctx = make_context(RiskLevel.LOW)
    engine = PolicyEngine()
    enriched = engine.execute(ctx)
    policy = enriched.security_policy
    assert policy.encryption_required is False
    assert policy.rotation_interval == "0d"


def test_validation_error_on_conflict(monkeypatch) -> None:
    """Patch the builder to produce a policy with rotation but no encryption."""
    from ace.policy.policy_builder import PolicyBuilder
    class BadBuilder(PolicyBuilder):
        def build(self, decision):  # type: ignore[override]
            from ace.models import SecurityPolicy, SecurityLevel
            return SecurityPolicy(
                encryption_required=False,
                minimum_security_level=SecurityLevel.LOW,
                integrity_verification_required=False,
                confidentiality_required=False,
                availability_required=False,
                authentication_required=False,
                audit_logging_required=False,
                tamper_detection_required=False,
                post_quantum_ready_required=False,
                hybrid_encryption_allowed=False,
                key_rotation_enabled=True,
                rotation_interval="30d",
                migration_allowed=False,
                versioning_required=False,
                compliance_requirements=[],
                storage_isolation_required=False,
                hardware_protection_preferred=False,
                key_escrow_allowed=False,
                multi_party_approval_required=False,
                disaster_recovery_required=False,
                business_criticality="low",
                operational_constraints=[],
            )
    monkeypatch.setattr(PolicyEngine, "_builder", BadBuilder())
    ctx = make_context(RiskLevel.LOW)
    engine = PolicyEngine()
    with pytest.raises(PolicyError):
        engine.execute(ctx)


def test_full_pipeline_integration() -> None:
    """Run the full ACE pipeline and verify a SecurityPolicy is attached."""
    from ace.engine import AdaptiveCryptographyEngine
    secret = dummy_secret()
    engine = AdaptiveCryptographyEngine()
    ctx = engine.execute(secret, Operation.ENCRYPT)
    assert ctx.security_policy is not None
    assert isinstance(ctx.security_policy, SecurityPolicy)
