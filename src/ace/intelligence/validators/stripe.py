'''Stripe secret key validator.
Preserves the original logic for ``sk_live_`` and ``sk_test_`` prefixes.
''' 

from __future__ import annotations

import re

from .base import BaseValidator
from ..validation_models import ValidationAnalysis

class StripeValidator(BaseValidator):
    """Validator for Stripe secret keys.
    Supports ``sk_live_`` and ``sk_test_`` prefixes.
    """

    def validate(self, secret: str) -> ValidationAnalysis:
        checks = []
        issues = []
        if secret.startswith("sk_live_") or secret.startswith("sk_test_"):
            checks.append("Prefix valid")
        else:
            issues.append("Stripe key missing 'sk_live_' or 'sk_test_' prefix")
        if len(secret) >= 32:
            checks.append("Length sufficient")
        else:
            issues.append("Stripe key too short")
        if re.fullmatch(r"[A-Za-z0-9_]+", secret):
            checks.append("Character set valid")
        else:
            issues.append("Invalid characters in Stripe key")
        score = int((len(checks) / 3) * 100)
        is_valid = len(issues) == 0 and score > 0
        confidence = score / 100.0 if is_valid else score / 200.0
        return ValidationAnalysis(
            is_valid=is_valid,
            provider="Stripe",
            secret_type="API Key",
            validation_score=score,
            confidence=confidence,
            issues=issues,
            warnings=[],
            validated_checks=checks,
        )
