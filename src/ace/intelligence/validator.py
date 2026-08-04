'''Validator module – orchestrates provider‑specific structural validation.
All provider‑specific logic lives in ``src/ace/intelligence/validators`` and
is registered via ``ValidatorRegistry``.  This file only coordinates the flow
and preserves the original public API.
''' 

from __future__ import annotations

from typing import Optional, Dict

from .fingerprint import FingerprintEngine
from .validation_models import ValidationAnalysis
from .registry.validator_registry import ValidatorRegistry

class ValidatorEngine:
    """Orchestrator for validation.
    1. Use provided fingerprint or detect provider using ``FingerprintEngine``.
    2. Retrieve a provider‑specific validator from ``ValidatorRegistry``.
    3. Execute ``validate`` and return the ``ValidationAnalysis``.
    """

    def analyze(self, secret: str, fingerprint=None) -> ValidationAnalysis:
        # Use provided fingerprint or detect provider via fingerprint engine.
        if fingerprint is not None:
            fp = fingerprint
        else:
            fp = FingerprintEngine.detect(secret)
        provider = fp.provider
        secret_type = fp.credential_type
        # No provider detected – cannot validate.
        if not provider:
            return ValidationAnalysis(
                is_valid=False,
                provider=None,
                secret_type=None,
                validation_score=0,
                confidence=0.1,
                issues=["Provider could not be identified – validation unavailable"],
                warnings=[],
                validated_checks=[],
            )
        # Retrieve validator for the detected provider.
        validator = ValidatorRegistry.get(provider)
        if validator is None:
            # Provider detected but no validator registered.
            return ValidationAnalysis(
                is_valid=False,
                provider=provider,
                secret_type=secret_type,
                validation_score=0,
                confidence=0.2,
                issues=[f"No structural validator implemented for provider '{provider}'"],
                warnings=[],
                validated_checks=[],
            )
        # Run provider‑specific validation.
        result = validator.validate(secret)
        # Ensure the result carries the detected provider/type (in case validator
        # uses generic names).
        return ValidationAnalysis(
            is_valid=result.is_valid,
            provider=provider,
            secret_type=secret_type,
            validation_score=result.validation_score,
            confidence=result.confidence,
            issues=result.issues,
            warnings=result.warnings,
            validated_checks=result.validated_checks,
        )
