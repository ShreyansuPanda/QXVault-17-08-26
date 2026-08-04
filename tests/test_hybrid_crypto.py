"""End‑to‑end tests for legacy AES and hybrid AES + ML‑KEM encryption/decryption.

The suite validates:
* Correct encryption/decryption for the standard AES profile.
* Correct hybrid workflow (payload fields, round‑trip encryption/decryption).
* Proper error handling for malformed hybrid payloads.
* Backward compatibility with legacy payloads.
* Distinct ciphertext/nonce/encapsulated_key across multiple encryptions.
"""

# Ensure the project root (which contains the ``ace`` package) is on ``sys.path``
# when the test file is executed directly (e.g. ``python tests/test_hybrid_crypto.py``).
# ``pytest`` adds the root automatically, so this block is harmless during normal test runs.
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from datetime import datetime

from ace.crypto.engine import CryptoEngine
from ace.crypto.mlkem_provider import MLKEMProvider
from ace.crypto.pq_key_manager import PQKeyManager
from ace.models import (
    Secret,
    SecretType,
    Operation,
    Request,
    ExecutionContext,
)
from ace.crypto.constants import SupportedAlgorithm
from ace.crypto.exceptions import CryptoError

# ---------------------------------------------------------------------------
# Helper to build a minimal ExecutionContext for a given profile name.
# ---------------------------------------------------------------------------

def _build_context(secret_value: str, profile_name: str) -> ExecutionContext:
    secret = Secret(
        identifier="test-id",
        name="test",
        value=secret_value,
        secret_type=SecretType.API_KEY,
        description=None,
        metadata_reference=None,
        labels={},
        creation_time=datetime.utcnow(),
        expiration_time=None,
        owner="tester",
    )
    request = Request(
        request_id="req-1",
        operation=Operation.ENCRYPT,
        timestamp=datetime.utcnow(),
        user_id="u1",
        project_id="p1",
        correlation_id="c1",
    )
    from ace.decision.catalog import CRYPTO_PROFILES
    profile = CRYPTO_PROFILES[profile_name]
    ctx = ExecutionContext(
        request=request,
        secret=secret,
        metadata=None,
        context_id="ctx-1",
        pipeline_stage=None,
        processing_state=None,
        start_time=datetime.utcnow(),
        crypto_execution_profile=profile,
    )
    return ctx

engine = CryptoEngine()

# ---------------------------------------------------------------------------
# Test 1 – Standard AES encrypt/decrypt
# ---------------------------------------------------------------------------
def test_standard_aes_cycle():
    ctx = _build_context("plain‑aes", "STANDARD_AES")
    enc_ctx = engine.execute(ctx)
    payload = enc_ctx.encrypted_payload
    assert payload.ciphertext
    assert payload.nonce
    assert payload.algorithm == SupportedAlgorithm.AES256_GCM
    assert not getattr(payload, "hybrid", False)

    # Decrypt path – switch operation
    dec_ctx = ExecutionContext(
        request=ctx.request._replace(operation=Operation.DECRYPT),
        secret=ctx.secret,
        encrypted_payload=payload,
        metadata=None,
        context_id="ctx-2",
        pipeline_stage=None,
        processing_state=None,
        start_time=datetime.utcnow(),
    )
    dec_res = engine.execute(dec_ctx)
    assert dec_res.secret.value == "plain‑aes"

# ---------------------------------------------------------------------------
# Test 2 – Hybrid encrypt/decrypt
# ---------------------------------------------------------------------------
def test_hybrid_cycle():
    ctx = _build_context("plain‑hybrid", "HYBRID_AES_MLKEM")
    enc_ctx = engine.execute(ctx)
    p = enc_ctx.encrypted_payload
    # Verify hybrid‑specific fields
    assert p.hybrid is True
    assert p.encapsulated_key is not None
    assert p.key_id == PQKeyManager.get_key_id()
    assert p.secondary_algorithm == SupportedAlgorithm.KYBER1024
    assert p.execution_strategy == "HYBRID_AES_MLKEM"

    # Decrypt
    dec_ctx = ExecutionContext(
        request=ctx.request._replace(operation=Operation.DECRYPT),
        secret=ctx.secret,
        encrypted_payload=p,
        metadata=None,
        context_id="ctx-2",
        pipeline_stage=None,
        processing_state=None,
        start_time=datetime.utcnow(),
    )
    dec_res = engine.execute(dec_ctx)
    assert dec_res.secret.value == "plain‑hybrid"

# ---------------------------------------------------------------------------
# Test 3 – Wrong PQ key identifier
# ---------------------------------------------------------------------------
def test_invalid_key_id():
    ctx = _build_context("bad‑key", "HYBRID_AES_MLKEM")
    enc_ctx = engine.execute(ctx)
    p = enc_ctx.encrypted_payload.model_copy(update={"key_id": "invalid-key"})
    dec_ctx = ExecutionContext(
        request=ctx.request._replace(operation=Operation.DECRYPT),
        secret=ctx.secret,
        encrypted_payload=p,
        metadata=None,
        context_id="ctx-2",
        pipeline_stage=None,
        processing_state=None,
        start_time=datetime.utcnow(),
    )
    with pytest.raises(CryptoError, match="Unknown PQ key identifier"):
        engine.execute(dec_ctx)

# ---------------------------------------------------------------------------
# Test 4 – Missing encapsulated_key
# ---------------------------------------------------------------------------
def test_missing_encapsulated_key():
    ctx = _build_context("missing‑encap", "HYBRID_AES_MLKEM")
    enc_ctx = engine.execute(ctx)
    p = enc_ctx.encrypted_payload.model_copy(update={"encapsulated_key": None})
    dec_ctx = ExecutionContext(
        request=ctx.request._replace(operation=Operation.DECRYPT),
        secret=ctx.secret,
        encrypted_payload=p,
        metadata=None,
        context_id="ctx-2",
        pipeline_stage=None,
        processing_state=None,
        start_time=datetime.utcnow(),
    )
    with pytest.raises(CryptoError, match="Hybrid payload missing encapsulated key"):
        engine.execute(dec_ctx)

# ---------------------------------------------------------------------------
# Test 5 – Legacy payload compatibility (no hybrid fields)
# ---------------------------------------------------------------------------
def test_legacy_payload():
    # First encrypt with standard profile, then strip hybrid fields
    ctx = _build_context("legacy‑plain", "STANDARD_AES")
    enc_ctx = engine.execute(ctx)
    p = enc_ctx.encrypted_payload.model_copy(
        update={
            "encapsulated_key": None,
            "secondary_algorithm": None,
            "hybrid": False,
            "execution_strategy": None,
            "key_id": None,
        }
    )
    dec_ctx = ExecutionContext(
        request=ctx.request._replace(operation=Operation.DECRYPT),
        secret=ctx.secret,
        encrypted_payload=p,
        metadata=None,
        context_id="ctx-2",
        pipeline_stage=None,
        processing_state=None,
        start_time=datetime.utcnow(),
    )
    dec_res = engine.execute(dec_ctx)
    assert dec_res.secret.value == "legacy‑plain"

# ---------------------------------------------------------------------------
# Test 6 – Multiple hybrid encryptions
# ---------------------------------------------------------------------------
def test_multiple_hybrid_encryptions():
    secrets = [f"msg-{i}" for i in range(5)]
    payloads = []
    for txt in secrets:
        ctx = _build_context(txt, "HYBRID_AES_MLKEM")
        enc = engine.execute(ctx)
        payloads.append(enc.encrypted_payload)

    # Verify all fields differ
    assert len({p.ciphertext for p in payloads}) == 5
    assert len({p.nonce for p in payloads}) == 5
    assert len({p.encapsulated_key for p in payloads}) == 5

    # Decrypt each and verify plaintext matches original
    for txt, payload in zip(secrets, payloads):
        dec_ctx = ExecutionContext(
            request=ctx.request._replace(operation=Operation.DECRYPT),
            secret=ctx.secret,
            encrypted_payload=payload,
            metadata=None,
            context_id="ctx-multi",
            pipeline_stage=None,
            processing_state=None,
            start_time=datetime.utcnow(),
        )
        res = engine.execute(dec_ctx)
        assert res.secret.value == txt

# ---------------------------------------------------------------------------
# Test 7 – Payload field validation
# ---------------------------------------------------------------------------
def test_payload_fields():
    # Hybrid payload
    ctx = _build_context("field‑check", "HYBRID_AES_MLKEM")
    hybrid = engine.execute(ctx).encrypted_payload
    for field in (
        "ciphertext",
        "nonce",
        "algorithm",
        "encapsulated_key",
        "secondary_algorithm",
        "hybrid",
        "execution_strategy",
        "key_id",
    ):
        assert getattr(hybrid, field) is not None or field == "hybrid"

    # Standard AES payload – hybrid fields stay at defaults
    ctx_std = _build_context("field‑std", "STANDARD_AES")
    std = engine.execute(ctx_std).encrypted_payload
    assert std.ciphertext
    assert std.nonce
    assert std.algorithm == SupportedAlgorithm.AES256_GCM
    assert std.encapsulated_key is None
    assert std.secondary_algorithm is None
    assert std.hybrid is False
    assert std.execution_strategy is None
    assert std.key_id is None
