'''Metadata intelligence module.
Enriches contextual information supplied by previous intelligence stages.
Current provider inference is a temporary backward‑compatible fallback.
''' 

from __future__ import annotations

from typing import List, Dict, Optional

from .types import MetadataAnalysis

_ENV_KEYWORDS = {
    "prod": "Production",
    "production": "Production",
    "dev": "Development",
    "development": "Development",
    "test": "Testing",
    "staging": "Staging",
}

_BUSINESS_KEYWORDS = {
    "stripe": "Payments",
    "paypal": "Payments",
    "billing": "Payments",
    "auth": "Authentication",
    "oauth": "Authentication",
    "jwt": "Authentication",
    "github": "Development",
    "gitlab": "Development",
    "aws": "Cloud Infrastructure",
    "azure": "Cloud Infrastructure",
    "gcp": "Cloud Infrastructure",
    "google": "Cloud Infrastructure",
}

# Provider keyword mapping for simple inference from secret name.
# Keys are lower‑case substrings that may appear in the secret's name;
# values are the canonical provider names used elsewhere in the system.
_PROVIDER_KEYWORDS = {
    "openai": "OpenAI",
    "aws": "AWS",
    "azure": "Azure",
    "gcp": "Google Cloud",
    "google": "Google Cloud",
    "github": "GitHub",
    "gitlab": "GitLab",
    "stripe": "Stripe",
    "slack": "Slack",
    "discord": "Discord",
}


_COMPLIANCE_MAP = {
    "pci": "PCI-DSS",
    "hipaa": "HIPAA",
    "soc2": "SOC2",
    "gdpr": "GDPR",
}

class MetadataEngine:
    """Enriches contextual metadata supplied by previous intelligence stages.
    Returns a :class:`MetadataAnalysis` dataclass.
    Current provider inference is a temporary backward‑compatible fallback.
    """

    @staticmethod
    def _infer_provider(name: str) -> str:
        """Infer a provider name from the secret's name.

        Simple keyword lookup; returns "Unknown" when no match is found.
        This is a temporary fallback – in the integrated Secret Intelligence Engine
        the provider should be supplied by ``FingerprintAnalysis`` instead of
        being inferred from the raw secret name.
        """
        lower = name.lower()
        for kw, prov in _PROVIDER_KEYWORDS.items():
            if kw in lower:
                return prov
        return "Unknown"

    @staticmethod
    def _infer_environment(name: str) -> str:
        """Infer the deployment environment from the secret's name.

        Returns one of "Production", "Development", "Testing", "Sandbox" or "Unknown".
        TODO: In future versions this may consume fingerprint metadata instead of the raw secret.
        """
        lower = name.lower()
        for kw, env in _ENV_KEYWORDS.items():
            if kw in lower:
                return env
        return "Unknown"

    @staticmethod
    def _infer_business_domain(provider: str) -> str:
        """Infer a high‑level business domain based on the provider name.

        Returns a domain string or "General" when the provider is not recognized.
        """
        # Mapping from provider identifiers to business domains.
        _PROVIDER_BUSINESS_MAP = {
            "OpenAI": "AI",
            "AWS": "Cloud Infrastructure",
            "Azure": "Cloud Infrastructure",
            "Google Cloud": "Cloud Infrastructure",
            "GitHub": "Development",
            "GitLab": "Development",
            "Stripe": "Payments",
            "Slack": "Messaging",
            "Discord": "Messaging",
        }
        return _PROVIDER_BUSINESS_MAP.get(provider, "General")

    @staticmethod
    def _infer_compliance(labels: Dict[str, str]) -> List[str]:
        """Extract compliance tags from label dict.

        Labels with keys ``compliance``, ``compliance_tag`` or ``regulation`` are
        inspected; values are split on commas and mapped through ``_COMPLIANCE_MAP``.
        """
        tags: List[str] = []
        for k, v in labels.items():
            if k.lower() in {"compliance", "compliance_tag", "regulation"}:
                for token in v.lower().split(','):
                    token = token.strip()
                    if token in _COMPLIANCE_MAP:
                        tags.append(_COMPLIANCE_MAP[token])
        return tags

    @staticmethod
    def _infer_rotation_policy(environment: str) -> str:
        """Return a recommended rotation interval based on environment.

        Mapping:
        * Production → "30‑Day Rotation"
        * Development → "90‑Day Rotation"
        * Testing → "60‑Day Rotation"
        * Anything else → "60‑Day Rotation"
        """
        if environment == "Production":
            return "30‑Day Rotation"
        if environment == "Development":
            return "90‑Day Rotation"
        if environment == "Testing":
            return "60‑Day Rotation"
        return "60‑Day Rotation"



    @classmethod
    def analyze(cls, name: str, labels: Optional[Dict[str, str]] = None) -> MetadataAnalysis:
        # Provider inference (not stored in MetadataAnalysis, but added to additional)
        provider = cls._infer_provider(name)
        # Environment, business domain, rotation, compliance are inferred separately
        environment = cls._infer_environment(name)
        business_domain = cls._infer_business_domain(provider)
        rotation = cls._infer_rotation_policy(environment)
        compliance = []
        if labels:
            compliance = cls._infer_compliance(labels)
        # Build the analysis result; provider is stored in the ``additional`` dict
        return MetadataAnalysis(
            environment=environment,
            business_domain=business_domain,
            compliance_tags=compliance,
            rotation_recommendation=rotation,
            additional={"source_name": name, "provider": provider},
        )
