"""API controller functions.

Each controller validates input, delegates to ``VaultAPIService`` and returns a
consistent response model. Errors from the service are mapped to appropriate
HTTP status codes.
"""

from __future__ import annotations

from ace.storage.exceptions import DuplicateSecretError, SecretNotFoundError

from .schemas import (
    CreateSecretRequest,
    UpdateSecretRequest,
    SecretResponse,
    SecretListResponse,
    RevealSecretResponse,
    SuccessResponse,
)
from .responses import make_success
from .exceptions import BadRequestError, NotFoundError, ConflictError, InternalServerError

def _get_service():
    """Lazy import of the singleton VaultAPIService to break circular dependency."""
    from api.app import _service as vault_api_service
    return vault_api_service
# Imported lazily inside functions to avoid circular import

# ---------------------------------------------------------------------
# Controller implementations
# ---------------------------------------------------------------------

def create_secret(request: CreateSecretRequest) -> SuccessResponse:
    try:
        stored = _get_service().create_secret(
            identifier=request.identifier,
            name=request.name,
            value=request.value,
            secret_type=request.secret_type,
            labels=request.labels,
        )
        resp = SecretResponse(
            secret_id=stored.secret_id,
            name=stored.name,
            algorithm=stored.algorithm,
            created_at=stored.created_at,
            updated_at=stored.updated_at,
            metadata=stored.metadata.model_dump(),
        )
        return make_success("Secret stored successfully.", resp)
    except ValueError as exc:
        raise BadRequestError(str(exc)) from exc
    except DuplicateSecretError as exc:
        raise ConflictError(str(exc)) from exc
    except Exception as exc:
        raise InternalServerError(str(exc)) from exc


def list_secrets() -> SuccessResponse:
    try:
        stored = _get_service().list_secrets()
        resp = SecretListResponse(
            secrets=[
                SecretResponse(
                    secret_id=s.secret_id,
                    name=s.name,
                    algorithm=s.algorithm,
                    created_at=s.created_at,
                    updated_at=s.updated_at,
                    metadata=s.metadata.model_dump(),
                )
                for s in stored
            ]
        )
        return make_success("Secrets retrieved.", resp)
    except Exception as exc:
        raise InternalServerError(str(exc)) from exc


def get_secret(secret_id: str) -> SuccessResponse:
    try:
        stored = _get_service().get_secret(secret_id)
        resp = SecretResponse(
            secret_id=stored.secret_id,
            name=stored.name,
            algorithm=stored.algorithm,
            created_at=stored.created_at,
            updated_at=stored.updated_at,
            metadata=stored.metadata.model_dump(),
        )
        return make_success("Secret retrieved.", resp)
    except SecretNotFoundError as exc:
        raise NotFoundError(str(exc)) from exc
    except Exception as exc:
        raise InternalServerError(str(exc)) from exc


def update_secret(secret_id: str, request: UpdateSecretRequest) -> SuccessResponse:
    try:
        stored = _get_service().update_secret(
            secret_id=secret_id,
            value=request.value,
            name=request.name,
            labels=request.labels,
        )
        resp = SecretResponse(
            secret_id=stored.secret_id,
            name=stored.name,
            algorithm=stored.algorithm,
            created_at=stored.created_at,
            updated_at=stored.updated_at,
            metadata=stored.metadata.model_dump(),
        )
        return make_success("Secret updated successfully.", resp)
    except ValueError as exc:
        raise BadRequestError(str(exc)) from exc
    except SecretNotFoundError as exc:
        raise NotFoundError(str(exc)) from exc
    except Exception as exc:
        raise InternalServerError(str(exc)) from exc


def delete_secret(secret_id: str) -> SuccessResponse:
    try:
        _get_service().delete_secret(secret_id)
        return make_success("Secret deleted.")
    except SecretNotFoundError as exc:
        raise NotFoundError(str(exc)) from exc
    except Exception as exc:
        raise InternalServerError(str(exc)) from exc


def reveal_secret(secret_id: str) -> SuccessResponse:
    """Decrypt and reveal the plaintext of a stored secret."""
    try:
        revealed = _get_service().reveal_secret(secret_id)
        resp = RevealSecretResponse(
            secret_id=revealed.secret_id,
            name=revealed.name,
            plaintext=revealed.plaintext,
        )
        return make_success("Secret revealed successfully.", resp)
    except SecretNotFoundError as exc:
        raise NotFoundError(str(exc)) from exc
    except Exception as exc:
        raise InternalServerError(str(exc)) from exc
