"""Validator component for the Context Builder subsystem.

Ensures that a provided :class:`ace.models.Secret` contains all required
structural fields. Raises :class:`ace.exceptions.validation.ValidationError`
on failure.
"""

from __future__ import annotations

from ace.exceptions.validation import ValidationError
from ace.models import Secret, SecretType

__all__: list[str] = ["Validator"]


class Validator:
    """Validate required fields of a :class:`Secret`.

    This component performs only structural validation – no business logic or
    entropy checks are performed here.
    """

    _required_fields = (
        "identifier",
        "name",
        "value",
        "secret_type",
        "creation_time",
        "owner",
    )

    def validate(self, secret: Secret) -> None:
        """Validate ``secret``.

        Raises:
            ValidationError: If any required field is missing, empty, or of an
                invalid type.
        """
        for field in self._required_fields:
            value = getattr(secret, field, None)
            if value in (None, ""):
                raise ValidationError(f"Missing required field: {field}")
        # Ensure ``secret_type`` is a valid ``SecretType`` enum member.
        if not isinstance(secret.secret_type, SecretType):
            raise ValidationError("secret_type must be a valid SecretType enum value")
