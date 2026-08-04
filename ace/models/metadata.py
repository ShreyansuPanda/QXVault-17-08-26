"""Model describing metadata associated with a secret.

Purpose:
    Provides contextual information used for compliance, retention and
    operational decisions.
Owner:
    Governance Service
Created By:
    Ingestion Layer
Consumed By:
    Risk Engine, Policy Engine, Audit Service
Lifecycle:
    Created together with the secret and retained for the secret's lifetime.
Example:
    >>> from ace.models import SecretMetadata
    >>> meta = SecretMetadata(
    ...     environment="production",
    ...     compliance="PCI-DSS",
    ...     retention="5y",
    ...     application="payment-service",
    ...     region="us-east-1",
    ...     department="finance",
    ...     owner="finance-team",
    ...     purpose="API authentication",
    ...     tags=["critical", "external"],
    ...     labels={"team": "payments"},
    ... )
"""

from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

__all__: list[str] = ["SecretMetadata"]


class SecretMetadata(BaseModel):
    """Descriptive metadata for a secret.

    All fields are optional except ``environment`` which defaults to ``unknown``
    to avoid accidental omission.
    """

    model_config = ConfigDict(frozen=True)

    environment: str = Field(..., description="Operational environment (dev, prod, etc.)")
    compliance: Optional[str] = Field(None, description="Compliance regime identifier")
    retention: Optional[str] = Field(None, description="Retention period, e.g., '5y'")
    application: Optional[str] = Field(None, description="Application owning the secret")
    region: Optional[str] = Field(None, description="Geographic region")
    department: Optional[str] = Field(None, description="Organizational department")
    owner: Optional[str] = Field(None, description="Owner of the secret")
    purpose: Optional[str] = Field(None, description="Intended purpose of the secret")
    tags: Optional[List[str]] = Field(None, description="Free‑form tags")
    labels: Optional[Dict[str, str]] = Field(None, description="Key‑value labels")
