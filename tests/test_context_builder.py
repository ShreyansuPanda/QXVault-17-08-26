"""Tests for the Context Builder subsystem.

Covers validator, normalizer, metadata extractor, type detector and the
orchestrating builder.
"""

from __future__ import annotations

import pytest
from ace.exceptions.validation import ValidationError
from datetime import datetime

from ace.models import Secret, SecretType, Operation
from ace.context.builder import ContextBuilder
from ace.context.validator import Validator
from ace.context.normalizer import Normalizer
from ace.context.metadata_extractor import MetadataExtractor
from ace.context.type_detector import TypeDetector


def make_secret(**overrides) -> Secret:
    base = {
        "identifier": "sec-001",
        "name": "Test Secret",
        "value": " top-secret ",
        "secret_type": SecretType.OTHER,
        "description": "  A secret  ",
        "metadata_reference": None,
        "labels": {"env": "production"},
        "creation_time": datetime.utcnow(),
        "expiration_time": None,
        "owner": "team-a ",
    }
    base.update(overrides)
    return Secret(**base)


def test_validator_accepts_valid_secret() -> None:
    secret = make_secret()
    Validator().validate(secret)  # should not raise


def test_validator_rejects_missing_field() -> None:
    secret = make_secret(identifier="")
    with pytest.raises(ValidationError):
        Validator().validate(secret)


def test_normalizer_strips_whitespace() -> None:
    secret = make_secret()
    normalized = Normalizer().normalize(secret)
    assert normalized.identifier == "sec-001"
    assert normalized.name == "Test Secret"
    assert normalized.value == "top-secret"
    assert normalized.owner == "team-a"
    assert normalized.description == "A secret"


def test_metadata_extractor_uses_label() -> None:
    secret = make_secret(labels={"env": "staging"})
    metadata = MetadataExtractor().extract(secret)
    assert metadata.environment == "staging"


def test_type_detector_returns_secret_type() -> None:
    secret = make_secret(secret_type=SecretType.API_KEY)
    detected = TypeDetector().detect(secret)
    assert detected == SecretType.API_KEY


def test_builder_creates_execution_context() -> None:
    secret = make_secret()
    ctx = ContextBuilder().build(secret, Operation.ENCRYPT)
    # Basic sanity checks
    assert ctx.secret.identifier == secret.identifier
    assert ctx.secret.name == secret.name
    assert ctx.request.operation == Operation.ENCRYPT
    assert ctx.metadata.environment == "production"
    assert ctx.processing_state.name == "PENDING"
