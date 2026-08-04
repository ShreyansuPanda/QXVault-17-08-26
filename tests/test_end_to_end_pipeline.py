import os, tempfile
from datetime import datetime

import pytest

from ace.models import Secret, SecretType, Operation, Request, ExecutionContext, ContextId, PipelineStage, ProcessingState
from ace.engine import AdaptiveCryptographyEngine
from ace.storage.service import VaultStorageService
from ace.storage.engine import StorageEngine
from ace.storage.repository import StorageRepository
from ace.storage.sqlite_provider import SQLiteProvider
from ace.crypto.engine import CryptoEngine


def build_engine_and_storage():
    tmp_dir = tempfile.mkdtemp()
    db_path = os.path.join(tmp_dir, "vault.db")
    provider = SQLiteProvider(db_path)
    repository = StorageRepository(provider)
    storage_engine = StorageEngine(repository)
    storage_service = VaultStorageService(storage_engine)
    adaptive_engine = AdaptiveCryptographyEngine()
    return adaptive_engine, storage_service


def encrypt_secret(secret: Secret):
    adaptive_engine, storage_service = build_engine_and_storage()
    ctx = adaptive_engine.execute(secret, Operation.ENCRYPT)
    storage_service.save_secret(ctx)
    return ctx


def decrypt_context(ctx: ExecutionContext) -> str:
    request = Request(
        request_id="dec-" + ctx.request.request_id,
        operation=Operation.DECRYPT,
        timestamp=datetime.utcnow(),
        user_id=ctx.request.user_id,
        project_id=ctx.request.project_id,
        correlation_id=ctx.request.correlation_id,
    )
    dec_ctx = ctx.model_copy(update={"request": request})
    crypto_engine = CryptoEngine()
    result = crypto_engine.execute(dec_ctx)
    return result.secret.value


def test_standard_aes_end_to_end():
    secret = Secret(
        identifier="std-001",
        name="Standard API Key",
        value="my-secret",
        secret_type=SecretType.API_KEY,
        description=None,
        metadata_reference=None,
        labels={"env": "test"},
        creation_time=datetime.utcnow(),
        expiration_time=None,
        owner="owner",
    )
    ctx = encrypt_secret(secret)
    assert ctx.classification is not None
    assert ctx.risk_profile is not None
    assert ctx.security_policy is not None
    assert ctx.crypto_execution_profile is not None
    assert ctx.crypto_execution_profile.profile_name == "STANDARD_AES"
    assert ctx.encrypted_payload is not None
    assert ctx.encrypted_payload.hybrid is False
    recovered = decrypt_context(ctx)
    assert recovered == secret.value


def test_hybrid_aes_mlkem_end_to_end():
    secret = Secret(
        identifier="hyb-001",
        name="Hybrid Secret",
        value="hybrid-secret",
        secret_type=SecretType.API_KEY,
        description=None,
        metadata_reference=None,
        labels={"env": "confidential"},
        creation_time=datetime.utcnow(),
        expiration_time=None,
        owner="owner",
    )
    ctx = encrypt_secret(secret)
    assert ctx.crypto_execution_profile is not None
    assert ctx.crypto_execution_profile.profile_name == "HYBRID_AES_MLKEM"
    payload = ctx.encrypted_payload
    assert payload.hybrid is True
    assert payload.encapsulated_key is not None
    assert payload.secondary_algorithm is not None
    assert payload.execution_strategy is not None
    assert payload.key_id is not None
    recovered = decrypt_context(ctx)
    assert recovered == secret.value


def test_multiple_secrets_unique_ciphertext_and_nonce():
    secrets = [
        Secret(
            identifier=f"s{i}",
            name=f"Secret {i}",
            value=f"value-{i}",
            secret_type=SecretType.API_KEY,
            description=None,
            metadata_reference=None,
            labels={"env": "test"},
            creation_time=datetime.utcnow(),
            expiration_time=None,
            owner="owner",
        )
        for i in range(5)
    ]
    adaptive_engine, storage_service = build_engine_and_storage()
    contexts = []
    for secret in secrets:
        ctx = adaptive_engine.execute(secret, Operation.ENCRYPT)
        storage_service.save_secret(ctx)
        contexts.append(ctx)
    ciphertexts = {c.encrypted_payload.ciphertext for c in contexts}
    nonces = {c.encrypted_payload.nonce for c in contexts}
    assert len(ciphertexts) == len(secrets)
    assert len(nonces) == len(secrets)
    for ctx in contexts:
        assert decrypt_context(ctx) == ctx.secret.value


def _decrypt_from_storage(adaptive_engine, storage_service, stored) -> str:
    """Decrypt a secret using only data from storage via to_encrypted_payload()."""
    payload = stored.to_encrypted_payload()
    
    # Create a minimal secret for the decryption context
    from ace.models import Secret as SecretModel, SecretType
    secret = SecretModel(
        identifier=stored.secret_id,
        name=stored.name,
        value="",  # placeholder, will be overwritten
        secret_type=SecretType.API_KEY,
        description=None,
        metadata_reference=None,
        labels=stored.metadata.labels or {},
        creation_time=stored.created_at,
        expiration_time=None,
        owner="test",
    )
    
    # Build minimal request for decryption
    request = Request(
        request_id=f"dec-{stored.secret_id}",
        operation=Operation.DECRYPT,
        timestamp=datetime.utcnow(),
        user_id="test-user",
        project_id="test-project",
        correlation_id="test-corr",
    )
    
    # Build minimal ExecutionContext for decryption - need a ContextId
    from ace.models import ExecutionContext, ContextId, PipelineStage, ProcessingState
    dec_ctx = ExecutionContext(
        request=request,
        secret=secret,
        metadata=None,
        context_id=ContextId(f"dec-{stored.secret_id}"),
        pipeline_stage=PipelineStage.ENCRYPTION,
        processing_state=ProcessingState.IN_PROGRESS,
        start_time=datetime.utcnow(),
        end_time=None,
        encrypted_payload=payload,
    )
    
    result = adaptive_engine.gateway.execute(dec_ctx)
    return result.secret.value


def test_standard_aes_persistence_decrypt():
    """Standard AES secret: encrypt -> store -> retrieve -> reconstruct -> decrypt."""
    secret = Secret(
        identifier="std-persist-001",
        name="Standard Persistence Test",
        value="standard-secret-value",
        secret_type=SecretType.API_KEY,
        description=None,
        metadata_reference=None,
        labels={"env": "test"},
        creation_time=datetime.utcnow(),
        expiration_time=None,
        owner="owner",
    )
    adaptive_engine, storage_service = build_engine_and_storage()

    # Encrypt and store
    ctx = adaptive_engine.execute(secret, Operation.ENCRYPT)
    assert ctx.crypto_execution_profile.profile_name == "STANDARD_AES"
    assert ctx.encrypted_payload.hybrid is False
    storage_service.save_secret(ctx)

    # Retrieve from storage (fresh instance, no in-memory payload)
    stored = storage_service.retrieve_secret(secret.identifier)

    # Verify all required fields present
    assert stored.ciphertext
    assert stored.nonce
    assert stored.algorithm
    assert stored.metadata is not None

    # Reconstruct payload and decrypt using only storage data
    recovered = _decrypt_from_storage(adaptive_engine, storage_service, stored)
    assert recovered == secret.value


def test_hybrid_aes_mlkem_persistence_decrypt():
    """Hybrid AES+ML-KEM secret: encrypt -> store -> retrieve -> reconstruct -> decrypt."""
    secret = Secret(
        identifier="hyb-persist-001",
        name="Hybrid Persistence Test",
        value="hybrid-secret-value",
        secret_type=SecretType.API_KEY,
        description=None,
        metadata_reference=None,
        labels={"env": "confidential"},
        creation_time=datetime.utcnow(),
        expiration_time=None,
        owner="owner",
    )
    adaptive_engine, storage_service = build_engine_and_storage()

    # Encrypt and store
    ctx = adaptive_engine.execute(secret, Operation.ENCRYPT)
    assert ctx.crypto_execution_profile.profile_name == "HYBRID_AES_MLKEM"
    payload = ctx.encrypted_payload
    assert payload.hybrid is True
    assert payload.encapsulated_key is not None
    assert payload.secondary_algorithm is not None
    assert payload.execution_strategy is not None
    assert payload.key_id is not None
    storage_service.save_secret(ctx)

    # Retrieve from storage
    stored = storage_service.retrieve_secret(secret.identifier)

    # Verify hybrid fields persisted
    assert stored.metadata.hybrid is True
    assert stored.metadata.encapsulated_key is not None
    assert stored.metadata.pq_key_id is not None
    assert stored.metadata.execution_strategy is not None
    assert stored.metadata.secondary_algorithm is not None

    # Reconstruct payload and decrypt using only storage data
    recovered = _decrypt_from_storage(adaptive_engine, storage_service, stored)
    assert recovered == secret.value
