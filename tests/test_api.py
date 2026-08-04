"""Integration tests for the QxVault REST API.

These tests exercise the full request lifecycle, ensuring that the API
correctly orchestrates ACE and the Vault storage service.
"""

from __future__ import annotations

import os
import tempfile

import pytest
from fastapi.testclient import TestClient

from api.app import app

# Use a temporary SQLite file for isolation.
@pytest.fixture(scope="function", autouse=True)
def clean_db():
    # Remove any existing vault.db before each test.
    db_path = os.path.join(os.getcwd(), "vault.db")
    if os.path.exists(db_path):
        os.remove(db_path)
    yield
    # Cleanup after test.
    if os.path.exists(db_path):
        os.remove(db_path)

client = TestClient(app)

SECRET_PAYLOAD = {
    "identifier": "sec-001",
    "name": "Test Secret",
    "value": "super-secret",
    "secret_type": "API_KEY",
    "labels": {"env": "prod"},
}


def test_create_and_get_secret():
    # Create
    resp = client.post("/api/v1/vault/secrets", json=SECRET_PAYLOAD)
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    secret_id = data["data"]["secret_id"]
    assert secret_id == SECRET_PAYLOAD["identifier"]
    # Retrieve
    resp = client.get(f"/api/v1/vault/secrets/{secret_id}")
    assert resp.status_code == 200
    retrieved = resp.json()["data"]
    assert retrieved["secret_id"] == secret_id
    assert retrieved["name"] == SECRET_PAYLOAD["name"]


def test_duplicate_secret_returns_conflict():
    client.post("/api/v1/vault/secrets", json=SECRET_PAYLOAD)
    resp = client.post("/api/v1/vault/secrets", json=SECRET_PAYLOAD)
    assert resp.status_code == 409
    assert resp.json()["success"] is False


def test_list_secrets():
    client.post("/api/v1/vault/secrets", json=SECRET_PAYLOAD)
    resp = client.get("/api/v1/vault/secrets")
    assert resp.status_code == 200
    lst = resp.json()["data"]["secrets"]
    assert any(s["secret_id"] == SECRET_PAYLOAD["identifier"] for s in lst)


def test_update_secret():
    client.post("/api/v1/vault/secrets", json=SECRET_PAYLOAD)
    update_payload = {"value": "new-value", "name": "Updated Name", "labels": {"env": "dev"}}
    resp = client.put(f"/api/v1/vault/secrets/{SECRET_PAYLOAD['identifier']}", json=update_payload)
    assert resp.status_code == 200
    updated = resp.json()["data"]
    assert updated["name"] == "Updated Name"


def test_delete_secret():
    client.post("/api/v1/vault/secrets", json=SECRET_PAYLOAD)
    resp = client.delete(f"/api/v1/vault/secrets/{SECRET_PAYLOAD['identifier']}")
    assert resp.status_code == 200
    # Verify deletion
    resp = client.get(f"/api/v1/vault/secrets/{SECRET_PAYLOAD['identifier']}")
    assert resp.status_code == 404


def test_reveal_secret_standard_aes():
    """Reveal a standard AES-encrypted secret."""
    client.post("/api/v1/vault/secrets", json=SECRET_PAYLOAD)
    secret_id = SECRET_PAYLOAD["identifier"]
    
    resp = client.get(f"/api/v1/vault/secrets/{secret_id}/reveal")
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["data"]["secret_id"] == secret_id
    assert data["data"]["name"] == SECRET_PAYLOAD["name"]
    assert data["data"]["plaintext"] == SECRET_PAYLOAD["value"]


def test_reveal_secret_hybrid():
    """Reveal a hybrid AES+ML-KEM encrypted secret."""
    hybrid_payload = {
        "identifier": "hyb-001",
        "name": "Hybrid Secret",
        "value": "hybrid-secret-value",
        "secret_type": "API_KEY",
        "labels": {"env": "confidential"},
    }
    client.post("/api/v1/vault/secrets", json=hybrid_payload)
    secret_id = hybrid_payload["identifier"]
    
    resp = client.get(f"/api/v1/vault/secrets/{secret_id}/reveal")
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["data"]["secret_id"] == secret_id
    assert data["data"]["plaintext"] == hybrid_payload["value"]


def test_reveal_secret_not_found():
    """Reveal non-existent secret returns 404."""
    resp = client.get("/api/v1/vault/secrets/non-existent/reveal")
    assert resp.status_code == 404
    assert resp.json()["success"] is False


def test_reveal_secret_corrupted_payload():
    """Reveal with corrupted stored data returns 500."""
    # Create a secret
    client.post("/api/v1/vault/secrets", json=SECRET_PAYLOAD)
    secret_id = SECRET_PAYLOAD["identifier"]
    
    # Directly corrupt the stored ciphertext in the database
    import sqlite3
    db_path = os.path.join(os.getcwd(), "vault.db")
    conn = sqlite3.connect(db_path)
    conn.execute("UPDATE secrets SET ciphertext = ? WHERE secret_id = ?", (b"corrupted", secret_id))
    conn.commit()
    conn.close()
    
    # Attempt to reveal - should fail
    resp = client.get(f"/api/v1/vault/secrets/{secret_id}/reveal")
    assert resp.status_code == 500
    assert resp.json()["success"] is False
