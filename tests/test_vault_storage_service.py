"""Tests for the Vault Storage Service.

Covers save, retrieve, update, delete, list, existence checks and validation.
"""

from __future__ import annotations

import os
import tempfile
from datetime import datetime

import pytest

from ace.models import Secret, SecretType, Operation, ExecutionContext, Request
from ace.storage.service import VaultStorageService
from ace.storage.engine import StorageEngine
from ace.storage.repository import StorageRepository
from ace.storage.sqlite_provider import SQLiteProvider
from ace.storage.exceptions import DuplicateSecretError, SecretNotFoundError
from ace.crypto.constants import CryptoAlgorithm

# Helper to create a minimal ExecutionContext with an encrypted payload using the full ACE pipeline.
def build_encrypted_context(secret: Secret) -> ExecutionContext:
    from ace.engine import AdaptiveCryptographyEngine
    engine = AdaptiveCryptographyEngine()
    # Execute the full pipeline (including CryptoEngine) to obtain an encrypted payload.
    ctx = engine.execute(secret, Operation.ENCRYPT)
    return ctx

@pytest.fixture(scope="function")
def storage_service() -> VaultStorageService:
    # Use a temporary SQLite file.
    tmp_dir = tempfile.mkdtemp()
    db_path = os.path.join(tmp_dir, "vault.db")
    provider = SQLiteProvider(db_path)
    repository = StorageRepository(provider)
    engine = StorageEngine(repository)
    service = VaultStorageService(engine)
    return service

def dummy_secret() -> Secret:
    return Secret(
        identifier="sec-001",
        name="Test Secret",
        value="super-secret-value",
        secret_type=SecretType.API_KEY,
        description=None,
        metadata_reference=None,
        labels={"env": "prod"},
        creation_time=datetime.utcnow(),
        expiration_time=None,
        owner="owner",
    )

def test_save_and_retrieve(storage_service: VaultStorageService):
    secret = dummy_secret()
    ctx = build_encrypted_context(secret)
    storage_service.save_secret(ctx)
    stored = storage_service.retrieve_secret(secret.identifier)
    assert stored.secret_id == secret.identifier
    assert stored.name == secret.name
    assert stored.algorithm == CryptoAlgorithm.AES_256_GCM
    assert stored.ciphertext == ctx.encrypted_payload.ciphertext
    assert stored.nonce == ctx.encrypted_payload.nonce

def test_duplicate_save_raises(storage_service: VaultStorageService):
    secret = dummy_secret()
    ctx = build_encrypted_context(secret)
    storage_service.save_secret(ctx)
    with pytest.raises(DuplicateSecretError):
        storage_service.save_secret(ctx)

def test_update_secret(storage_service: VaultStorageService):
    secret = dummy_secret()
    ctx = build_encrypted_context(secret)
    storage_service.save_secret(ctx)
    # Modify the secret value and re‑encrypt.
    secret = Secret(
        identifier=secret.identifier,
        name=secret.name,
        value="new-value",
        secret_type=secret.secret_type,
        description=secret.description,
        metadata_reference=secret.metadata_reference,
        labels=secret.labels,
        creation_time=secret.creation_time,
        expiration_time=secret.expiration_time,
        owner=secret.owner,
    )
    updated_ctx = build_encrypted_context(secret)
    storage_service.update_secret(updated_ctx)
    stored = storage_service.retrieve_secret(secret.identifier)
    assert stored.ciphertext == updated_ctx.encrypted_payload.ciphertext
    assert stored.nonce == updated_ctx.encrypted_payload.nonce
    assert stored.updated_at > stored.created_at

def test_delete_secret(storage_service: VaultStorageService):
    secret = dummy_secret()
    ctx = build_encrypted_context(secret)
    storage_service.save_secret(ctx)
    storage_service.delete_secret(secret.identifier)
    with pytest.raises(SecretNotFoundError):
        storage_service.retrieve_secret(secret.identifier)

def test_list_and_exists(storage_service: VaultStorageService):
    secret1 = dummy_secret()
    ctx1 = build_encrypted_context(secret1)
    storage_service.save_secret(ctx1)
    secret2 = Secret(
        identifier="sec-002",
        name="Another",
        value="val2",
        secret_type=SecretType.PASSWORD,
        description=None,
        metadata_reference=None,
        labels={"env": "dev"},
        creation_time=datetime.utcnow(),
        expiration_time=None,
        owner="owner2",
    )
    ctx2 = build_encrypted_context(secret2)
    storage_service.save_secret(ctx2)
    all_secrets = storage_service.list_secrets()
    assert len(all_secrets) == 2
    ids = {s.secret_id for s in all_secrets}
    assert {"sec-001", "sec-002"} == ids
    assert storage_service.exists("sec-001") is True
    assert storage_service.exists("nonexistent") is False
