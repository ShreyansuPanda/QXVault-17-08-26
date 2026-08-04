"""Type detector component for the Context Builder subsystem.

Determines the :class:`ace.models.SecretType` of a ``Secret``.
"""

from __future__ import annotations

from ace.models import Secret, SecretType

__all__: list[str] = ["TypeDetector"]


class TypeDetector:
    """Detect the secret type.

    If ``secret.secret_type`` is already set, it is returned. Otherwise the
    special ``SecretType.UNKNOWN`` value is returned.
    """

    def detect(self, secret: Secret) -> SecretType:
        """Return the existing ``secret_type`` or ``SecretType.UNKNOWN``.
        """
        if secret.secret_type:
            return secret.secret_type
        return SecretType.UNKNOWN
