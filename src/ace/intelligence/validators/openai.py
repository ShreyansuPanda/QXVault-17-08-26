'''OpenAI API key validator.
Validates structure based on the original implementation in ``validator.py``.
''' 

from __future__ import annotations

import re

from .base import BaseValidator
from ..validation_models import ValidationAnalysis

class OpenAIValidator(BaseValidator):
    """Validator for OpenAI API keys.
    Expected format: ``sk-proj-<alphanumeric[_-]...>`` with a reasonable length.
    """

    def validate(self, secret: str) -> ValidationAnalysis:
        checks = []
        issues = []
        if not secret.startswith("sk-proj-"):
            issues.append("Missing OpenAI prefix 'sk-proj-'")
        else:
            checks.append("Prefix valid")
        if len(secret) < 20:
            issues.append("OpenAI key too short")
        else:
            checks.append("Length sufficient")
        if re.fullmatch(r"[A-Za-z0-9_-]+", secret):
            checks.append("Character set valid")
        else:
            issues.append("Invalid characters in OpenAI key")
        score = int((len(checks) / 3) * 100)
        is_valid = len(issues) == 0 and score > 0
        confidence = score / 100.0 if is_valid else score / 200.0
        return ValidationAnalysis(
            is_valid=is_valid,
            provider="OpenAI",
            secret_type="API Key",
            validation_score=score,
            confidence=confidence,
            issues=issues,
            warnings=[],
            validated_checks=checks,
        )
