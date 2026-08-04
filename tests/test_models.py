"""Pytest suite for ACE domain models.

The tests verify construction, validation, JSON serialization, nested model
serialization, and frozen (immutable) behaviour for all models defined in
``ace.models`` after the production‑grade refinements.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError
from datetime import datetime, timezone
from typing import Any

from ace.models import (
    Request,
    Operation,
    Secret,
    SecretType,
    SecretMetadata,
    ExecutionContext,
    PipelineStage,
    ProcessingState,
    ContextId,
    RiskProfile,
    SecurityPolicy,
    DecisionReport,
    CryptoProfile,
    EncryptionResult,
    StorageResult,
    AuditEvent,
    SeverityLevel,
    AuditCategory,
    TelemetryEvent,
)
from ace.constants.algorithms import SupportedAlgorithm
from ace.constants.risk import RiskLevel
from ace.constants.storage import StorageProvider

# Helper to get a naive UTC datetime (Pydantic v2 accepts both naive and aware)
def now() -> datetime:
    return datetime.now(timezone.utc)


def test_request_model() -> None:
    req = Request(
        request_id="req-1",
        operation=Operation.ENCRYPT,
        timestamp=now(),
        user_id="user-42",
        project_id="proj-7",
        correlation_id="corr-99",
    )
    data = req.model_dump()
    assert data["operation"] == "encrypt"
    json_str = req.model_dump_json()
    assert "encrypt" in json_str
    with pytest.raises(ValidationError):
        req.operation = Operation.DECRYPT


def test_secret_model() -> None:
    sec = Secret(
        identifier="sec-001",
        name="API Key",
        value="s3cr3t",
        secret_type=SecretType.API_KEY,
        description="Key for external API",
        metadata_reference="meta-001",
        labels={"env": "prod"},
        creation_time=now(),
        expiration_time=None,
        owner="finance-team",
    )
    assert sec.secret_type == SecretType.API_KEY
    with pytest.raises(ValidationError):
        sec.value = "new"


def test_secret_metadata_model() -> None:
    meta = SecretMetadata(
        environment="production",
        compliance="PCI-DSS",
        retention="5y",
        application="payment-service",
        region="us-east-1",
        department="finance",
        owner="finance-team",
        purpose="API authentication",
        tags=["critical", "external"],
        labels={"team": "payments"},
    )
    assert meta.environment == "production"
    # List fields are mutable; ensure we can append without error
    meta.tags.append("new")
    assert "new" in meta.tags


def test_execution_context_nested() -> None:
    ctx = ExecutionContext(
        request=Request(
            request_id="req-2",
            operation=Operation.STORE,
            timestamp=now(),
            user_id="user-7",
            project_id="proj-3",
            correlation_id="corr-2",
        ),
        secret=Secret(
            identifier="sec-002",
            name="DB Password",
            value="pwd",
            secret_type=SecretType.PASSWORD,
            creation_time=now(),
            owner="db-team",
        ),
        metadata=SecretMetadata(environment="dev"),
        context_id="ctx-001",
        pipeline_stage=PipelineStage.INGESTION,
        processing_state=ProcessingState.PENDING,
        start_time=now(),
        end_time=None,
    )
    assert ctx.pipeline_stage == PipelineStage.INGESTION
    assert ctx.risk_profile is None
    dump = ctx.model_dump()
    assert dump["request"]["operation"] == "store"
    with pytest.raises(ValidationError):
        ctx.request = ctx.request


def test_risk_profile_model() -> None:
    rp = RiskProfile(
        risk_score=7.5,
        risk_level=RiskLevel.HIGH,
        sensitivity="confidential",
        threats=["brute_force"],
        compliance_flags=["PCI-DSS"],
        confidence=0.92,
        reasoning="Multiple failed login attempts",
        recommendations=["rotate_key"],
    )
    assert rp.risk_level == RiskLevel.HIGH
    with pytest.raises(ValidationError):
        rp.risk_score = 0


def test_security_policy_model() -> None:
    from ace.models.security_policy import SecurityLevel
    sp = SecurityPolicy(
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
        key_rotation_enabled=False,
        rotation_interval="0d",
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
    assert sp.encryption_required is False
    # List fields are mutable; ensure we can append without error
    sp.compliance_requirements.append("PCI-DSS")
    assert "PCI-DSS" in sp.compliance_requirements


def test_decision_report_model() -> None:
    dr = DecisionReport(
        selected_policy="strict",
        selected_algorithm=SupportedAlgorithm.AES256_GCM,
        selected_storage=StorageProvider.VAULT,
        decision_reason="Compliance requirement",
        confidence=0.99,
        alternative_decisions=["lenient"],
        rejected_options=["none"],
        rationale="Policy mandates encryption with AES",
        warnings=[],
        recommendations=["enable_audit"],
    )
    assert dr.selected_algorithm == SupportedAlgorithm.AES256_GCM
    with pytest.raises(ValidationError):
        dr.confidence = 0.5


def test_crypto_profile_model() -> None:
    cp = CryptoProfile(
        algorithm=SupportedAlgorithm.AES256_GCM,
        mode="GCM",
        key_size=256,
        hybrid_enabled=False,
        pqc_enabled=False,
        integrity_mode="AES-GCM",
    )
    assert cp.key_size == 256
    with pytest.raises(ValidationError):
        cp.hybrid_enabled = True


def test_encryption_result_model() -> None:
    er = EncryptionResult(
        ciphertext=b"rawbytes",
        algorithm=SupportedAlgorithm.AES256_GCM,
        key_version="v1",
        integrity_metadata={"tag": "abc"},
        encryption_metadata={"nonce": "xyz"},
    )
    assert er.ciphertext == b"rawbytes"
    with pytest.raises(ValidationError):
        er.ciphertext = b"other"


def test_storage_result_model() -> None:
    sr = StorageResult(
        provider=StorageProvider.VAULT,
        storage_identifier="vault:secret/data/api_key",
        version="1",
        region="us-east-1",
        replication=3,
        backup_status="completed",
        integrity_metadata={"checksum": "abc123"},
        verification_metadata={"signature": "def456"},
    )
    assert sr.provider == StorageProvider.VAULT
    with pytest.raises(ValidationError):
        sr.replication = 5


def test_audit_event_model() -> None:
    ae = AuditEvent(
        actor="crypto_engine",
        action="encrypt",
        timestamp=now(),
        target="secret-001",
        outcome="success",
        request_id="req-123",
        severity=SeverityLevel.INFO,
        category=AuditCategory.ACCESS,
    )
    assert ae.outcome == "success"
    with pytest.raises(ValidationError):
        ae.actor = "other"


def test_telemetry_event_model() -> None:
    te = TelemetryEvent(
        subsystem="crypto_engine",
        duration_ms=12.5,
        memory_usage_mb=15.2,
        cpu_usage_percent=3.4,
        latency_ms=5.0,
        warnings=[],
        errors=[],
        request_id="req-123",
        trace_id="trace-abc",
        span_id="span-xyz",
    )
    assert te.subsystem == "crypto_engine"
    with pytest.raises(ValidationError):
        te.duration_ms = 0
