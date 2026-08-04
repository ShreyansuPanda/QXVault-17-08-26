"""Secret classification package.

Provides the `SecretCategory` enum and the `SecretClassification` dataclass.
"""

from .models import SecretCategory, SecretClassification
from .rules import classify_secret

__all__: list[str] = ["SecretCategory", "SecretClassification", "classify_secret"]