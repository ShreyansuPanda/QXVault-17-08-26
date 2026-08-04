"""Tests for the ACE exception hierarchy.
"""

from __future__ import annotations

import pytest

from ace.exceptions import (
    ACEError,
    GatewayError,
    CryptoError,
    PolicyError,
    RiskError,
    StorageError,
    ValidationError,
    TelemetryError,
)


def test_exception_inheritance() -> None:
    """All concrete exceptions should subclass ACEError."""
    for exc_cls in (
        GatewayError,
        CryptoError,
        PolicyError,
        RiskError,
        StorageError,
        ValidationError,
        TelemetryError,
    ):
        instance = exc_cls(message="test")
        assert isinstance(instance, ACEError)
        assert isinstance(instance, Exception)


def test_exception_properties_and_serialisation() -> None:
    exc = PolicyError(
        message="policy violation",
        error_code="POL001",
        details={"policy": "strict"},
        recommended_action="Enable lenient mode",
    )
    assert exc.message == "policy violation"
    assert exc.error_code == "POL001"
    assert exc.details == {"policy": "strict"}
    assert exc.recommended_action == "Enable lenient mode"
    d = exc.to_dict()
    assert d == {
        "message": "policy violation",
        "error_code": "POL001",
        "details": {"policy": "strict"},
        "recommended_action": "Enable lenient mode",
    }
