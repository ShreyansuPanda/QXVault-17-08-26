"""Classification models.

`SecretCategory` enumerates the supported high‑level secret categories.
`SecretClassification` is an immutable dataclass that captures the result of a
simple rule‑based classification.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List


class SecretCategory(str, Enum):
    """Supported secret categories for the vault."""

    API_KEY = "API_KEY"
    DATABASE_PASSWORD = "DATABASE_PASSWORD"
    JWT = "JWT"
    SSL_CERT = "SSL_CERT"
    TOKEN = "TOKEN"
    OTHER = "OTHER"


@dataclass(frozen=True)
class SecretClassification:
    """Result of classifying a secret.

    * ``category`` – the matched :class:`SecretCategory`.
    * ``confidence`` – a float in ``[0, 1]`` indicating rule confidence.
    * ``source`` – description of the data source used for classification.
    * ``reasoning`` – short textual reasons for the decision.
    """

    category: SecretCategory
    confidence: float
    source: str
    reasoning: List[str]
