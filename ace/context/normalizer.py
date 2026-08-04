"""Normalizer component for the Context Builder subsystem.

Performs deterministic formatting of :class:`ace.models.Secret` fields and returns a
new, immutable ``Secret`` instance.
"""

from __future__ import annotations

from ace.models import Secret, SecretType

__all__: list[str] = ["Normalizer"]


class Normalizer:
    """Normalize textual fields of a ``Secret``.

    The normalizer does not alter the semantic meaning of the secret. It returns
    a new ``Secret`` instance, leaving the original untouched.
    """

    def normalize(self, secret: Secret) -> Secret:
        """Return a normalized copy of ``secret``.

        Normalization steps:
            * Trim leading/trailing whitespace from string attributes.
            * Preserve the original ``SecretType`` enum.
            * Normalise label keys to lower‑case and strip whitespace from
              values.
        """
        identifier = secret.identifier.strip()
        name = secret.name.strip()
        value = secret.value.strip()
        description = secret.description.strip() if secret.description else None
        metadata_reference = secret.metadata_reference
        # Normalise labels: keys to lower case, values stripped.
        if isinstance(secret.labels, dict):
            labels = {k.lower().strip(): v.strip() if isinstance(v, str) else v for k, v in secret.labels.items()}
        else:
            labels = None
        creation_time = secret.creation_time
        expiration_time = secret.expiration_time
        owner = secret.owner.strip()
        return Secret(
            identifier=identifier,
            name=name,
            value=value,
            secret_type=secret.secret_type,
            description=description,
            metadata_reference=metadata_reference,
            labels=labels,
            creation_time=creation_time,
            expiration_time=expiration_time,
            owner=owner,
        )
