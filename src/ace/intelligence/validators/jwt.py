'''JWT validator – validates the structural format of a JSON Web Token.
It checks for three sections, Base64URL‑decodable header and payload, and JSON
parsing of both.  No signature verification is performed.
''' 

from __future__ import annotations

import base64
import json
from typing import Optional

from .base import BaseValidator
from ..validation_models import ValidationAnalysis

def _base64url_decode(segment: str) -> Optional[bytes]:
    padding = (4 - len(segment) % 4) % 4
    if padding:
        segment += "=" * padding
    try:
        return base64.urlsafe_b64decode(segment)
    except Exception:
        return None

class JWTValidator(BaseValidator):
    """Validator for JWT tokens.
    Performs structural checks only – no signature verification.
    """

    def validate(self, secret: str) -> ValidationAnalysis:
        checks = []
        issues = []
        parts = secret.split('.')
        if len(parts) != 3:
            issues.append("JWT must have exactly three sections")
            return ValidationAnalysis(
                is_valid=False,
                provider="Generic",
                secret_type="JWT",
                validation_score=0,
                confidence=0.0,
                issues=issues,
                warnings=[],
                validated_checks=[],
            )
        checks.append("Three sections present")
        header_b64, payload_b64, signature_b64 = parts
        header_bytes = _base64url_decode(header_b64)
        if header_bytes is None:
            issues.append("Header is not valid Base64URL")
        else:
            try:
                json.loads(header_bytes.decode('utf-8'))
                checks.append("Header JSON decodable")
            except Exception:
                issues.append("Header does not contain valid JSON")
        payload_bytes = _base64url_decode(payload_b64)
        if payload_bytes is None:
            issues.append("Payload is not valid Base64URL")
        else:
            try:
                json.loads(payload_bytes.decode('utf-8'))
                checks.append("Payload JSON decodable")
            except Exception:
                issues.append("Payload does not contain valid JSON")
        # Signature format check – just ensure Base64URL‑compatible.
        if _base64url_decode(signature_b64) is not None:
            checks.append("Signature format valid")
        else:
            issues.append("Signature is not valid Base64URL")
        score = int((len(checks) / 4) * 100)
        is_valid = len(issues) == 0 and score > 0
        confidence = score / 100.0 if is_valid else score / 200.0
        return ValidationAnalysis(
            is_valid=is_valid,
            provider="Generic",
            secret_type="JWT",
            validation_score=score,
            confidence=confidence,
            issues=issues,
            warnings=[],
            validated_checks=checks,
        )
