'''AWS Access Key validator.
Re‑uses the original logic from ``validator.py``.
''' 

from __future__ import annotations

import re

from .base import BaseValidator
from ..validation_models import ValidationAnalysis

class AWSValidator(BaseValidator):
    """Validator for AWS Access Keys (format ``AKIA<16 uppercase alphanum>``)."""

    def validate(self, secret: str) -> ValidationAnalysis:
        checks = []
        issues = []
        if not secret.startswith("AKIA"):
            issues.append("Missing AWS prefix 'AKIA'")
        else:
            checks.append("Prefix valid")
        if len(secret) != 20:
            issues.append("AWS Access Key must be exactly 20 characters")
        else:
            checks.append("Length valid")
        if re.fullmatch(r"AKIA[0-9A-Z]{16}", secret):
            checks.append("Character set valid")
        else:
            if not issues:
                issues.append("AWS key contains invalid characters")
        score = int((len(checks) / 3) * 100)
        is_valid = len(issues) == 0 and score > 0
        confidence = score / 100.0 if is_valid else score / 200.0
        return ValidationAnalysis(
            is_valid=is_valid,
            provider="AWS",
            secret_type="Access Key",
            validation_score=score,
            confidence=confidence,
            issues=issues,
            warnings=[],
            validated_checks=checks,
        )
