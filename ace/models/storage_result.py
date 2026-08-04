"""Model representing the result of persisting a secret.

Purpose:
    Communicates where and how the secret was stored.
Owner:
    Storage Engine
Created By:
    Storage Service
Consumed By:
    Audit Service, Decision Reporter
Lifecycle:
    Produced after successful storage and retained for request lifecycle.
Example:
    >>> from ace.models import StorageResult
    >>> sr = StorageResult(
    ...     provider="hashicorp_vault",
    ...     storage_identifier="vault:secret/data/api_key",
    ...     version="1",
    ...     region="us-east-1",
    ...     replication=3,
    ...     backup_status="completed",
    ... )
"""

from __future__ import annotations

from typing import Dict, Optional
from pydantic import BaseModel, ConfigDict, Field
from ace.constants.storage import StorageProvider

__all__: list[str] = ["StorageResult"]


class StorageResult(BaseModel):
    """Immutable description of where a secret resides after storage."""

    model_config = ConfigDict(frozen=True)

    provider: StorageProvider = Field(..., description="Storage backend identifier")
    storage_identifier: str = Field(..., description="Unique identifier within the storage backend")
    version: str = Field(..., description="Version string of the stored secret")
    region: str = Field(..., description="Geographic region of storage")
    replication: int = Field(..., description="Number of replicas maintained")
    backup_status: str = Field(..., description="Backup status indicator")
    integrity_metadata: Optional[Dict[str, str]] = Field(
        None, description="Metadata for integrity verification (e.g., checksums)"
    )
    verification_metadata: Optional[Dict[str, str]] = Field(
        None, description="Additional verification metadata (e.g., signatures)"
    )
