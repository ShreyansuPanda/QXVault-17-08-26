'''GitHub Personal Access Token validator.
Implements the original checks for ``ghp_`` and ``github_pat_`` prefixes.
''' 

from __future__ import annotations

import re

from .base import BaseValidator
from ..validation_models import ValidationAnalysis

class GitHubValidator(BaseValidator):
    """Validator for GitHub PATs.
    Recognises ``ghp_`` and ``github_pat_`` prefixes.
    """

    def validate(self, secret: str) -> ValidationAnalysis:
        checks = []
        issues = []
        if secret.startswith("ghp_") or secret.startswith("github_pat_"):
            checks.append("Prefix valid")
        else:
            issues.append("GitHub token missing known prefix (ghp_ / github_pat_)")
        if len(secret) >= 40:
            checks.append("Length sufficient")
        else:
            issues.append("GitHub token too short")
        if re.fullmatch(r"[A-Za-z0-9_]+", secret):
            checks.append("Character set valid")
        else:
            issues.append("Invalid characters in GitHub token")
        score = int((len(checks) / 3) * 100)
        is_valid = len(issues) == 0 and score > 0
        confidence = score / 100.0 if is_valid else score / 200.0
        return ValidationAnalysis(
            is_valid=is_valid,
            provider="GitHub",
            secret_type="Personal Access Token",
            validation_score=score,
            confidence=confidence,
            issues=issues,
            warnings=[],
            validated_checks=checks,
        )
