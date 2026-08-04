"""Secret classification component.

Determines a high‑level classification for a secret.
If the ``ExecutionContext`` already contains a ``secret.secret_type`` it is
preserved; otherwise ``UNKNOWN`` is returned.
"""

from __future__ import annotations

from ace.models import Secret, SecretType

__all__: list[str] = ["SecretClassifier"]


class SecretClassifier:
    """Classify a secret based on its ``SecretType``.

    No heuristics or AI are used – the classification is a direct mapping.
    """

    def classify(self, secret: Secret) -> str:
        """Return the classification string.

        Args:
            secret: The immutable ``Secret`` model.
        Returns:
            A string representing the classification. ``UNKNOWN`` if not set.
        """
        if secret.secret_type and secret.secret_type != SecretType.UNKNOWN:
            return secret.secret_type.name
        return "UNKNOWN"
