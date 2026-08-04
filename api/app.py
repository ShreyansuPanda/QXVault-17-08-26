"""FastAPI application entry point.

Initialises all backend components exactly once and injects them into the
``VaultAPIService`` used by the API routes.
"""

from __future__ import annotations

from fastapi import FastAPI
from .exceptions import ConflictError, NotFoundError, InternalServerError

from ace.engine import AdaptiveCryptographyEngine
from ace.storage.service import VaultStorageService
from ace.storage.engine import StorageEngine
from ace.storage.repository import StorageRepository
from ace.storage.sqlite_provider import SQLiteProvider

from .routes import router
from .service import VaultAPIService

# Initialise backend components – performed once at application start‑up.
ace_engine = AdaptiveCryptographyEngine()
sqlite_provider = SQLiteProvider("vault.db")
repository = StorageRepository(sqlite_provider)
storage_engine = StorageEngine(repository)
vault_storage_service = VaultStorageService(storage_engine)

# Inject pre‑constructed dependencies into the API service.
vault_api_service = VaultAPIService(ace_engine, vault_storage_service)

app = FastAPI(title="QxVault API", version="1.0")
app.include_router(router)

# Exception handlers to return consistent ErrorResponse for API errors
from fastapi import Request
from fastapi.responses import JSONResponse
from .responses import ErrorResponse

@app.exception_handler(ConflictError)
@app.exception_handler(NotFoundError)
@app.exception_handler(InternalServerError)
async def conflict_exception_handler(request: Request, exc: ConflictError):
    err = ErrorResponse(success=False, message=exc.detail, data=None)
    return JSONResponse(status_code=exc.status_code, content=err.model_dump())


# Provide the service instance to controllers via a simple module‑level variable.
# Controllers import ``_service`` from this module.
_service = vault_api_service
