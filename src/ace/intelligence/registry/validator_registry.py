'''Validator registry – maps provider names to concrete validator instances.
The registry is populated at import time so ``ValidatorEngine`` can retrieve a
validator with ``ValidatorRegistry.get(provider)``.
''' 

from __future__ import annotations

from typing import Dict, Optional

# Import concrete validators.
from ..validators.openai import OpenAIValidator
from ..validators.aws import AWSValidator
from ..validators.github import GitHubValidator
from ..validators.stripe import StripeValidator
from ..validators.jwt import JWTValidator

class ValidatorRegistry:
    _registry: Dict[str, object] = {}

    @classmethod
    def register(cls, provider: str, validator) -> None:
        cls._registry[provider] = validator

    @classmethod
    def get(cls, provider: str) -> Optional[object]:
        return cls._registry.get(provider)

# Register built‑in validators.
ValidatorRegistry.register("OpenAI", OpenAIValidator())
ValidatorRegistry.register("AWS", AWSValidator())
ValidatorRegistry.register("GitHub", GitHubValidator())
ValidatorRegistry.register("Stripe", StripeValidator())
# JWTs are detected with provider "Generic" by the fingerprint engine.
ValidatorRegistry.register("Generic", JWTValidator())
