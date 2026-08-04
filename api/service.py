"""Service layer orchestrating ACE and vault storage.

The service receives fully‑validated request models from the API layer,
constructs domain ``Secret`` objects, runs the Adaptive Cryptography Engine
pipeline and persists the resulting encrypted payload via ``VaultStorageService``.
"""

from __future__ import annotations

from datetime import datetime
from typing import List

from ace.engine import AdaptiveCryptographyEngine
from ace.models import Secret, SecretType, Operation, ExecutionContext
from ace.storage.service import VaultStorageService
from ace.storage.models import StoredSecret
from ace.storage.models import StorageMetadata

__all__: list[str] = ["VaultAPIService"]


class VaultAPIService:
    """High‑level service exposing CRUD operations for encrypted secrets.

    The constructor receives already‑instantiated components, ensuring they are
    created only once at application start‑up.
    """

    def __init__(
        self,
        ace_engine: AdaptiveCryptographyEngine,
        storage_service: VaultStorageService,
    ) -> None:
        self._ace_engine = ace_engine
        self._storage_service = storage_service

    # ---------------------------------------------------------------------
    # Helper to construct a ``Secret`` model from API input.
    # ---------------------------------------------------------------------
    @staticmethod
    def _build_secret(
        identifier: str,
        name: str,
        value: str,
        secret_type: str,
        labels: dict | None = None,
    ) -> Secret:
        try:
            # Accept both enum name (e.g., "API_KEY") and value (e.g., "api_key")
            try:
                stype = SecretType[secret_type]
            except KeyError:
                stype = SecretType(secret_type.lower())
        except Exception as exc:
            raise ValueError(f"Invalid secret_type: {secret_type}") from exc
        return Secret(
            identifier=identifier,
            name=name,
            value=value,
            secret_type=stype,
            description=None,
            metadata_reference=None,
            labels=labels,
            creation_time=datetime.utcnow(),
            expiration_time=None,
            owner="api-client",
        )

    # ---------------------------------------------------------------------
    # Public CRUD methods used by the API controllers.
    # ---------------------------------------------------------------------
    def create_secret(self, identifier: str, name: str, value: str, secret_type: str, labels: dict | None = None) -> StoredSecret:
        """Create a new secret: run ACE pipeline and persist the encrypted payload."""
        secret = self._build_secret(identifier, name, value, secret_type, labels)
        ctx: ExecutionContext = self._ace_engine.execute(secret, Operation.ENCRYPT)
        # Preserve the original secret_type in storage metadata for later updates.
        stored = self._storage_service.save_secret(ctx)
        return stored

    def get_secret(self, secret_id: str) -> StoredSecret:
        return self._storage_service.retrieve_secret(secret_id)

    def list_secrets(self) -> List[StoredSecret]:
        return self._storage_service.list_secrets()

    def update_secret(self, secret_id: str, value: str, name: str | None = None, labels: dict | None = None) -> StoredSecret:
        """Update an existing secret while preserving its original secret_type.

        The secret_type is retrieved from the stored metadata if present; otherwise the
        default ``API_KEY`` is used.
        """
        existing = self._storage_service.retrieve_secret(secret_id)
        # Extract original secret_type from metadata additional field if stored.
        original_type = existing.metadata.additional.get("secret_type") if existing.metadata.additional else None
        secret_type = original_type or "API_KEY"
        secret = self._build_secret(
            identifier=secret_id,
            name=name or existing.name,
            value=value,
            secret_type=secret_type,
            labels=labels or existing.metadata.labels,
        )
        ctx: ExecutionContext = self._ace_engine.execute(secret, Operation.ENCRYPT)
        self._storage_service.update_secret(ctx)
        return self._storage_service.retrieve_secret(secret_id)

    def delete_secret(self, secret_id: str) -> None:
        self._storage_service.delete_secret(secret_id)

    def reveal_secret(self, secret_id: str):
        """Decrypt and reveal the plaintext of a stored secret.

        Returns an object with secret_id, name, and plaintext attributes.
        """
        from ace.models import Operation, Request, ExecutionContext, ContextId, PipelineStage, ProcessingState
        from ace.crypto.models import EncryptedPayload
        from ace.models.secret import SecretId

        # 1. Retrieve the stored secret
        stored = self._storage_service.retrieve_secret(secret_id)

        # 2. Reconstruct the encrypted payload from stored data
        payload = stored.to_encrypted_payload()

        # 3. Build a minimal secret for the decryption context
        from ace.models import Secret as SecretModel, SecretType
        secret = SecretModel(
            identifier=SecretId(stored.secret_id),
            name=stored.name,
            value="",  # placeholder, will be overwritten
            secret_type=SecretType.API_KEY,
            description=None,
            metadata_reference=None,
            labels=stored.metadata.labels or {},
            creation_time=stored.created_at,
            expiration_time=None,
            owner="api-client",
        )

        # 4. Build a minimal request for decryption
        from ace.models import Request, Operation
        request = Request(
            request_id=f"reveal-{stored.secret_id}",
            operation=Operation.DECRYPT,
            timestamp=datetime.utcnow(),
            user_id="api-client",
            project_id="api-project",
            correlation_id="reveal",
        )

        # 5. Build minimal ExecutionContext for decryption
        from ace.models import ExecutionContext, ContextId, PipelineStage, ProcessingState
        dec_ctx = ExecutionContext(
            request=request,
            secret=secret,
            metadata=None,
            context_id=ContextId(f"reveal-{stored.secret_id}"),
            pipeline_stage=PipelineStage.ENCRYPTION,
            processing_state=ProcessingState.IN_PROGRESS,
            start_time=datetime.utcnow(),
            end_time=None,
            encrypted_payload=payload,
        )

        # 6. Execute decryption through the ACE engine
        from ace.crypto.engine import CryptoEngine as CoreCryptoEngine
        core_engine = CoreCryptoEngine()
        result = core_engine.execute(dec_ctx)

        # Return object with secret_id, name, and plaintext attributes
        class RevealedSecret:
            def __init__(self, secret_id, name, plaintext):
                self.secret_id = secret_id
                self.name = name
                self.plaintext = plaintext

        return RevealedSecret(stored.secret_id, stored.name, result.secret.value)
