"""Tests for AdaptiveCryptographyEngine integration with Context Builder.

Ensures that the engine delegates to the Context Builder and the gateway pipeline.
"""

from __future__ import annotations

import pytest
from datetime import datetime

from ace.engine import AdaptiveCryptographyEngine
from ace.models import Secret, SecretType, Operation, ExecutionContext


def dummy_secret() -> Secret:
    """Create a minimal secret for testing."""
    return Secret(
        identifier="sec-001",
        name="Test Secret",
        value=" top-secret ",
        secret_type=SecretType.OTHER,
        description="  A secret  ",
        metadata_reference=None,
        labels={"env": "production"},
        creation_time=datetime.utcnow(),
        expiration_time=None,
        owner="team-a ",
    )


def test_engine_initialization() -> None:
    engine = AdaptiveCryptographyEngine()
    assert engine.gateway is not None
    assert isinstance(engine.version, str)


def test_engine_execute_returns_execution_context() -> None:
    engine = AdaptiveCryptographyEngine()
    secret = dummy_secret()
    result = engine.execute(secret, Operation.ENCRYPT)
    assert isinstance(result, ExecutionContext)
    # Secret should be normalized (whitespace trimmed)
    assert result.secret.name == "Test Secret"
    assert result.secret.value == "top-secret"
    assert result.secret.owner == "team-a"
    assert result.request.operation == Operation.ENCRYPT
    assert result.metadata.environment == "production"


def test_pipeline_stage_order(monkeypatch) -> None:
    """Patch all pipeline stage execute methods and verify order.

    The production pipeline is:
    ContextBuilder → SecretClassifierStage → RiskAnalyzer → PolicyEngine →
    CryptoSelectorStage → CryptoEngine → DecisionBuilder
    """
    call_order: list[str] = []
    def make_patcher(name: str):
        def _stage(ctx):
            call_order.append(name)
            return ctx
        return _stage
    # Import current pipeline stages
    from ace.stages.context_builder import ContextBuilder
    from ace.stages.secret_classifier import SecretClassifierStage
    from ace.stages.risk_analyzer import RiskAnalyzer
    from ace.stages.policy_engine import PolicyEngine
    from ace.stages.crypto_selector_stage import CryptoSelectorStage
    from ace.stages.crypto_engine import CryptoEngine
    from ace.stages.decision_builder import DecisionBuilder
    # Monkey‑patch each stage's execute method
    monkeypatch.setattr(ContextBuilder, "execute", lambda self, ctx: make_patcher("ContextBuilder")(ctx))
    monkeypatch.setattr(SecretClassifierStage, "execute", lambda self, ctx: make_patcher("SecretClassifierStage")(ctx))
    monkeypatch.setattr(RiskAnalyzer, "execute", lambda self, ctx: make_patcher("RiskAnalyzer")(ctx))
    monkeypatch.setattr(PolicyEngine, "execute", lambda self, ctx: make_patcher("PolicyEngine")(ctx))
    monkeypatch.setattr(CryptoSelectorStage, "execute", lambda self, ctx: make_patcher("CryptoSelectorStage")(ctx))
    monkeypatch.setattr(CryptoEngine, "execute", lambda self, ctx: make_patcher("CryptoEngine")(ctx))
    monkeypatch.setattr(DecisionBuilder, "execute", lambda self, ctx: make_patcher("DecisionBuilder")(ctx))
    # Execute the pipeline via the engine
    engine = AdaptiveCryptographyEngine()
    secret = dummy_secret()
    engine.execute(secret, Operation.ENCRYPT)
    # Expected order of execution
    expected = [
        "ContextBuilder",
        "SecretClassifierStage",
        "RiskAnalyzer",
        "PolicyEngine",
        "CryptoSelectorStage",
        "CryptoEngine",
        "DecisionBuilder",
    ]
    assert call_order == expected
