"""Supported storage provider identifiers.

Only identifiers are stored; concrete providers are implemented in later
sprints.
"""

from __future__ import annotations

from enum import Enum

__all__: list[str] = ["StorageProvider"]


class StorageProvider(str, Enum):
    """Enumeration of abstract storage back‑ends.

    The values are chosen to be easy to reference in configuration files.
    """

    IN_MEMORY = "in_memory"
    POSTGRESQL = "postgresql"
    SQLITE = "sqlite"
    VAULT = "hashicorp_vault"
    AWS_KMS = "aws_kms"
    AZURE_KEY_VAULT = "azure_key_vault"
    GCP_SECRET_MANAGER = "gcp_secret_manager"
