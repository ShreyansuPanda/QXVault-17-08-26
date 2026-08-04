"""Public VaultStorageService API.

Provides high‑level CRUD operations for encrypted secrets. The service does not
perform encryption or validation – those responsibilities belong to the ACE
pipeline and the StorageEngine respectively.
"""

from __future__ import annotations

from datetime import datetime
from typing import List

from ace.models import ExecutionContext
from .engine import StorageEngine
from .models import StoredSecret, StorageMetadata

__all__: list[str] = ["VaultStorageService"]


class VaultStorageService:
    """Facade exposing CRUD operations for encrypted secrets.

    All methods operate on immutable ``StoredSecret`` models and delegate to the
    underlying ``StorageEngine``.
    """

    def __init__(self, engine: StorageEngine) -> None:
        self._engine = engine

    def save_secret(self, context: ExecutionContext) -> StoredSecret:
        """Persist a newly encrypted secret.

        The ``ExecutionContext`` must contain an ``encrypted_payload`` and a ``secret``.
        The original ``secret_type`` is stored in the metadata ``additional`` field
        for later update operations.
        """
        payload = context.encrypted_payload
        if payload is None:
            raise ValueError("ExecutionContext missing encrypted_payload for save operation.")
        secret = context.secret
        # Safely extract optional enum/object values

        risk_level = (context.risk_profile.level.value if context.risk_profile else None)
        _cat = getattr(context.classification, "category", None)
        classification = _cat.value if _cat is not None else None
        _alg = getattr(context.crypto_execution_profile, "algorithm", None)
        primary_algorithm = _alg.value if _alg is not None else None
        _sec_alg = getattr(context.crypto_execution_profile, "secondary_algorithm", None)
        secondary_algorithm = _sec_alg.value if _sec_alg is not None else None
        _exec_strat = getattr(context.crypto_execution_profile, "execution_strategy", None)
        execution_strategy = _exec_strat  # may be None or string
        # Fallback to payload's execution_strategy if not in profile
        if execution_strategy is None:
            execution_strategy = getattr(context.encrypted_payload, "execution_strategy", None)
        _hyb = getattr(context.encrypted_payload, "hybrid", None)
        hybrid = _hyb
        _pq = getattr(context.encrypted_payload, "key_id", None)
        pq_key_id = _pq
        _enc_key = getattr(context.encrypted_payload, "encapsulated_key", None)
        encapsulated_key = _enc_key
        # Convert bytes to base64 string for JSON serialization
        encapsulated_key_b64 = None
        if encapsulated_key is not None:
            import base64
            encapsulated_key_b64 = base64.b64encode(encapsulated_key).decode()
        _rot = getattr(context.crypto_execution_profile, "rotation_days", None)
        rotation_days = _rot
        risk_score = (context.risk_profile.score.value if context.risk_profile else None)
        crypto_profile = getattr(context.crypto_execution_profile, "profile_name", None)
        # Canonical algorithm string for storage
        algorithm_str = payload.algorithm
        if algorithm_str == "AES256_GCM":
            algorithm_str = "AES-256-GCM"
        metadata = StorageMetadata(
            risk_level=risk_level,
            labels=secret.labels or {},
            # Adaptive‑cryptography decision metadata (optional)
            classification=classification,
            risk_score=risk_score,
            crypto_profile=crypto_profile,
            execution_strategy=execution_strategy,
            primary_algorithm=primary_algorithm,
            secondary_algorithm=secondary_algorithm,
            hybrid=hybrid,
            pq_key_id=pq_key_id,
            encapsulated_key=encapsulated_key_b64,
            rotation_days=rotation_days,
            encrypted_at=context.end_time,
            additional={
                "secret_type": secret.secret_type.name,
                "execution_strategy": execution_strategy,
            },
        )
        stored = StoredSecret(
            secret_id=secret.identifier,
            name=secret.name,
            ciphertext=payload.ciphertext,
            nonce=payload.nonce,
            algorithm=algorithm_str,
            metadata=metadata,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        self._engine.save(stored)
        return stored

    def retrieve_secret(self, secret_id: str) -> StoredSecret:
        """Fetch a stored secret by its identifier."""
        return self._engine.retrieve(secret_id)

    def update_secret(self, context: ExecutionContext) -> None:
        """Update an existing secret with a new encrypted payload.

        The ``secret_id`` must already exist; ``created_at`` is preserved.
        """
        payload = context.encrypted_payload
        if payload is None:
            raise ValueError("ExecutionContext missing encrypted_payload for update operation.")
        secret = context.secret
        existing = self._engine.retrieve(secret.identifier)
        # Safely extract optional enum/object values

        risk_level = (context.risk_profile.level.value if context.risk_profile else None)
        _cat = getattr(context.classification, "category", None)
        classification = _cat.value if _cat is not None else None
        _alg = getattr(context.crypto_execution_profile, "algorithm", None)
        primary_algorithm = _alg.value if _alg is not None else None
        _sec_alg = getattr(context.crypto_execution_profile, "secondary_algorithm", None)
        secondary_algorithm = _sec_alg.value if _sec_alg is not None else None
        _exec_strat = getattr(context.crypto_execution_profile, "execution_strategy", None)
        execution_strategy = _exec_strat  # may be None or string
        # Fallback to payload's execution_strategy if not in profile
        if execution_strategy is None:
            execution_strategy = getattr(context.encrypted_payload, "execution_strategy", None)
        _hyb = getattr(context.encrypted_payload, "hybrid", None)
        hybrid = _hyb
        _pq = getattr(context.encrypted_payload, "key_id", None)
        pq_key_id = _pq
        _enc_key = getattr(context.encrypted_payload, "encapsulated_key", None)
        encapsulated_key = _enc_key
        # Convert bytes to base64 string for JSON serialization
        encapsulated_key_b64 = None
        if encapsulated_key is not None:
            import base64
            encapsulated_key_b64 = base64.b64encode(encapsulated_key).decode()
        _rot = getattr(context.crypto_execution_profile, "rotation_days", None)
        rotation_days = _rot
        risk_score = (context.risk_profile.score.value if context.risk_profile else None)
        crypto_profile = getattr(context.crypto_execution_profile, "profile_name", None)
        # Canonical algorithm string for storage
        algorithm_str = payload.algorithm
        if algorithm_str == "AES256_GCM":
            algorithm_str = "AES-256-GCM"
        # Fallback to payload's execution_strategy if not in profile
        if execution_strategy is None:
            execution_strategy = getattr(context.encrypted_payload, "execution_strategy", None)
        metadata = StorageMetadata(
            risk_level=risk_level,
            labels=secret.labels or {},
            # Adaptive‑cryptography decision metadata (optional)
            classification=classification,
            risk_score=risk_score,
            crypto_profile=crypto_profile,
            execution_strategy=execution_strategy,
            primary_algorithm=primary_algorithm,
            secondary_algorithm=secondary_algorithm,
            hybrid=hybrid,
            pq_key_id=pq_key_id,
            encapsulated_key=encapsulated_key_b64,
            rotation_days=rotation_days,
            encrypted_at=context.end_time,
            additional={
                "secret_type": secret.secret_type.name,
                "execution_strategy": execution_strategy,
            },
        )
        updated = StoredSecret(
            secret_id=secret.identifier,
            name=secret.name,
            ciphertext=payload.ciphertext,
            nonce=payload.nonce,
            algorithm=algorithm_str,
            metadata=metadata,
            created_at=existing.created_at,
            updated_at=datetime.utcnow(),
        )
        self._engine.update(updated)

    def delete_secret(self, secret_id: str) -> None:
        self._engine.delete(secret_id)

    def list_secrets(self) -> List[StoredSecret]:
        print("[VAULT_STORAGE_SERVICE] 1 list_secrets entering")
        result = self._engine.list()
        print("[VAULT_STORAGE_SERVICE] 2 list_secrets returned {} items".format(len(result)))
        return result

    def exists(self, secret_id: str) -> bool:
        return self._engine.exists(secret_id)