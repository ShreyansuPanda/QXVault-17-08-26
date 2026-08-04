"""Model representing a sensitive secret.

Purpose:
    Holds the raw secret data and its descriptive attributes.
Owner:
    Secret Management Service
Created By:
    Ingestion Layer
Consumed By:
    Risk Engine, Policy Engine, Crypto Engine, Storage Engine
Lifecycle:
    Created when a secret is stored, enriched and finally retired after
    rotation or deletion.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Dict, NewType, Optional

from pydantic import BaseModel, ConfigDict, Field

# Strongly‑typed identifier value objects
SecretId = NewType('SecretId', str)
MetadataId = NewType('MetadataId', str)

class SecretType(str, Enum):
    """Enumerated categories of secrets."""

    API_KEY = "api_key"
    PASSWORD = "password"
    CERTIFICATE = "certificate"
    TOKEN = "token"
    OTHER = "other"
    UNKNOWN = "unknown"
    PRIVATE_KEY = "private_key"

__all__: list[str] = ["Secret", "SecretId", "MetadataId", "SecretType"]


class Secret(BaseModel):
    """Immutable representation of a secret.

    Fields are intentionally minimal; risk, policy, crypto and storage are
    modelled separately.
    """

    model_config = ConfigDict(frozen=True)

    identifier: SecretId = Field(..., description="Stable identifier for the secret")
    name: str = Field(..., description="Human‑readable name")
    value: str = Field(..., description="Raw secret value")
    secret_type: SecretType = Field(..., description="Category of the secret")
    description: Optional[str] = Field(None, description="Optional free‑form description")
    metadata_reference: Optional[MetadataId] = Field(
        None, description="Reference to associated SecretMetadata"
    )
    labels: Optional[Dict[str, str]] = Field(
        None, description="Arbitrary key‑value pairs for tagging"
    )
    creation_time: datetime = Field(..., description="Timestamp of creation")
    expiration_time: Optional[datetime] = Field(
        None, description="Optional expiry timestamp"
    )
    owner: str = Field(..., description="Owner entity for accountability")
