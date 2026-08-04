"""Simple validation helpers for dashboard forms.

We keep validation lightweight – the backend performs strict checks. The UI
only guards against empty required fields and ensures the secret type is one
of the supported enum values.
"""

from __future__ import annotations

from typing import List

# The backend defines the authoritative list of secret types in
# ``ace.models.secret.SecretType``.  We import that enum and use its values as the
# source of truth for validation.
from ace.models.secret import SecretType

# ``SUPPORTED_SECRET_TYPES`` is retained for backward‑compatibility with any
# external code that may import it, but its contents are derived from the enum.
SUPPORTED_SECRET_TYPES: List[str] = [member.value for member in SecretType]

__all__: list[str] = ["validate_non_empty", "validate_secret_type", "parse_labels"]


def validate_non_empty(value: str, field_name: str) -> None:
    """Raise ``ValueError`` if *value* is empty or whitespace only.
    """

    if not value or not value.strip():
        raise ValueError(f"{field_name} must not be empty.")


def validate_secret_type(secret_type: str) -> None:
    """Validate that *secret_type* is one of the supported values.
    """

    if secret_type not in SUPPORTED_SECRET_TYPES:
        raise ValueError(f"Unsupported secret type: {secret_type}. Allowed: {', '.join(SUPPORTED_SECRET_TYPES)}")


def parse_labels(label_str: str) -> dict:
    """Parse a label string into a ``dict[str, str]``.

    Accepts either multiline ``key=value`` lines or comma‑separated entries.
    Blank lines/entries are ignored. Whitespace around keys and values is
    stripped. Malformed entries raise ``ValueError`` with a clear message.
    Duplicate keys are overwritten by later values.
    """
    if not label_str:
        return {}
    # Normalise commas to newlines to support both formats
    normalized = label_str.replace(",", "\n")
    entries = [e.strip() for e in normalized.splitlines() if e.strip()]
    result: dict = {}
    for entry in entries:
        if "=" not in entry:
            raise ValueError("Labels must use key=value format.")
        key, value = entry.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            raise ValueError("Labels must use key=value format.")
        result[key] = value
    return result
