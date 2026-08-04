"""Metadata extractor component for the Context Builder subsystem.

Extracts deterministic metadata from a ``Secret`` without inventing values.
"""

from __future__ import annotations

from ace.models import SecretMetadata

__all__: list[str] = ["MetadataExtractor"]


class MetadataExtractor:
    """Derive a :class:`SecretMetadata` instance from a ``Secret``.

    Only fields that can be directly obtained from the secret are populated.
    All other fields remain ``None``.
    """

    def extract(self, secret) -> SecretMetadata:
        """Extract metadata.

        Currently extracts ``environment`` from a label named ``environment`` or ``env``
        if present; otherwise leaves it ``None``.
        """
        env = None
        if isinstance(secret.labels, dict):
            possible = secret.labels.get("environment") or secret.labels.get("env")
            if isinstance(possible, str) and possible:
                env = possible
        return SecretMetadata(environment=env)
