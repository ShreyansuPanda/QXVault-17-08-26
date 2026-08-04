"""Pydantic schemas for the QxVault API layer.

Defines request and response models used by the FastAPI controllers.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

# ---------------------- Request schemas ----------------------

class CreateSecretRequest(BaseModel):
    """Payload for creating a new secret."""

    identifier: str = Field(..., description="Unique secret identifier")
    name: str = Field(..., description="Human‑readable secret name")
    value: str = Field(..., description="Plaintext secret value")
    secret_type: str = Field(..., description="Secret type, e.g., API_KEY")
    labels: Optional[Dict[str, str]] = Field(default_factory=dict, description="Optional tags")


class UpdateSecretRequest(BaseModel):
    """Payload for updating an existing secret's value and optional metadata."""

    value: str = Field(..., description="New plaintext secret value")
    name: Optional[str] = Field(None, description="Optional new name")
    labels: Optional[Dict[str, str]] = Field(default_factory=dict, description="Optional new tags")

# ---------------------- Response schemas ----------------------

class SecretResponse(BaseModel):
    """Response model representing a stored secret (encrypted)."""

    secret_id: str
    name: str
    algorithm: str
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any]


class SecretListResponse(BaseModel):
    secrets: List[SecretResponse]


class RevealSecretResponse(BaseModel):
    """Response model for revealing a secret's plaintext."""

    secret_id: str
    name: str
    plaintext: Optional[str] = None


class SecretListResponse(BaseModel):
    secrets: List[SecretResponse]


class SuccessResponse(BaseModel):
    success: bool = True
    message: str
    data: Optional[Any] = None


class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    data: Optional[Any] = None
