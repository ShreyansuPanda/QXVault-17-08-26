'''Pattern registry for fingerprint detection.
Each pattern is a lightweight dataclass describing how a secret can be
identified.  The registry is a simple list; registration is performed via the
``register_pattern`` helper, making it easy for external code (or future ML
models) to add new entries without touching the core engine.
''' 

from __future__ import annotations

import re
import dataclasses
from typing import List, Callable, Optional

from .exceptions import PatternRegistrationError

@dataclasses.dataclass(frozen=True)
class Pattern:
    # Existing fields
    provider: str
    credential_type: str
    regex: Optional[re.Pattern] = None  # compiled regex for complex matches
    prefix: Optional[str] = None
    suffix: Optional[str] = None
    confidence: float = 1.0
    rotation_recommendation: Optional[str] = None
    sensitivity: str = "high"
    documentation: Optional[str] = None
    # New optional metadata fields – defaults preserve existing behavior
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    allowed_chars: Optional[str] = None
    validation_required: bool = True
    encryption_preference: str = "adaptive"
    description: Optional[str] = None
    # Pattern priority – higher = more specific (provider-specific > generic)
    priority: int = 0

# Global mutable registry – modules import this list to add patterns.
PATTERN_REGISTRY: List[Pattern] = []

def register_pattern(
    *,
    provider: str,
    credential_type: str,
    pattern: Optional[str] = None,
    prefix: Optional[str] = None,
    suffix: Optional[str] = None,
    confidence: float = 1.0,
    rotation_recommendation: Optional[str] = None,
    sensitivity: str = "high",
    documentation: Optional[str] = None,
    # New optional metadata arguments (default to None / sensible defaults)
    min_length: Optional[int] = None,
    max_length: Optional[int] = None,
    allowed_chars: Optional[str] = None,
    validation_required: bool = True,
    encryption_preference: str = "adaptive",
    description: Optional[str] = None,
    priority: int = 0,
) -> None:
    """Register a new fingerprint pattern.
    ``pattern`` – a raw regular‑expression string – is compiled with ``re.IGNORECASE``.
    Only one of ``pattern``, ``prefix`` or ``suffix`` is required.
    """
    if not any([pattern, prefix, suffix]):
        raise PatternRegistrationError("At least one of pattern, prefix or suffix must be provided.")
    compiled = re.compile(pattern, re.IGNORECASE) if pattern else None
    PATTERN_REGISTRY.append(
        Pattern(
            provider=provider,
            credential_type=credential_type,
            regex=compiled,
            prefix=prefix,
            suffix=suffix,
            confidence=confidence,
            rotation_recommendation=rotation_recommendation,
            sensitivity=sensitivity,
            documentation=documentation,
            min_length=min_length,
            max_length=max_length,
            allowed_chars=allowed_chars,
            validation_required=validation_required,
            encryption_preference=encryption_preference,
            description=description,
            priority=priority,
        )
    )

# ---------------------------------------------------------------------------
# Built‑in pattern definitions – a tiny subset to illustrate the approach.
# Real production code would ship 100+ entries in a data file.
# ---------------------------------------------------------------------------

def _load_builtin_patterns() -> None:
    # OpenAI API keys – typical form "sk-proj-..."
    register_pattern(
        provider="OpenAI",
        credential_type="API Key",
        prefix="sk-proj-",
        confidence=0.98,
        rotation_recommendation="30‑Day Rotation",
        documentation="OpenAI project scoped API key",
        priority=100,
    )
    # Anthropic API key – starts with "sk-ant-"
    register_pattern(
        provider="Anthropic",
        credential_type="API Key",
        prefix="sk-ant-",
        confidence=0.97,
        rotation_recommendation="30‑Day Rotation",
        documentation="Anthropic API key",
        priority=100,
    )
    # Google Gemini API key – prefix "gsk-"
    register_pattern(
        provider="Google Gemini",
        credential_type="API Key",
        prefix="gsk-",
        confidence=0.96,
        rotation_recommendation="30‑Day Rotation",
        documentation="Google Gemini API key",
        priority=100,
    )
    # Groq API key – prefix "gsk_"
    register_pattern(
        provider="Groq",
        credential_type="API Key",
        prefix="gsk_",
        confidence=0.95,
        rotation_recommendation="30‑Day Rotation",
        documentation="Groq API key",
        priority=100,
    )
    # Cohere API key – prefix "cohere-"
    register_pattern(
        provider="Cohere",
        credential_type="API Key",
        prefix="cohere-",
        confidence=0.95,
        rotation_recommendation="30‑Day Rotation",
        documentation="Cohere API key",
        priority=100,
    )
    # Mistral API key – prefix "mistral-"
    register_pattern(
        provider="Mistral",
        credential_type="API Key",
        prefix="mistral-",
        confidence=0.95,
        rotation_recommendation="30‑Day Rotation",
        documentation="Mistral API key",
        priority=100,
    )
    # DeepSeek API key – prefix "ds-"
    register_pattern(
        provider="DeepSeek",
        credential_type="API Key",
        prefix="ds-",
        confidence=0.94,
        rotation_recommendation="30‑Day Rotation",
        documentation="DeepSeek API key",
        priority=100,
    )
    # Hugging Face API key – prefix "hf_"
    register_pattern(
        provider="Hugging Face",
        credential_type="API Key",
        prefix="hf_",
        confidence=0.94,
        rotation_recommendation="30‑Day Rotation",
        documentation="Hugging Face API key",
        priority=100,
    )
    # Together AI API key – prefix "together_"
    register_pattern(
        provider="Together AI",
        credential_type="API Key",
        prefix="together_",
        confidence=0.94,
        rotation_recommendation="30‑Day Rotation",
        documentation="Together AI API key",
        priority=100,
    )
    # Replicate API key – prefix "rpk_"
    register_pattern(
        provider="Replicate",
        credential_type="API Key",
        prefix="rpk_",
        confidence=0.94,
        rotation_recommendation="30‑Day Rotation",
        documentation="Replicate API key",
        priority=100,
    )
    # AWS Secret Key – 40 base64 characters (approx). Using regex.
    register_pattern(
        provider="AWS",
        credential_type="Secret Key",
        pattern=r"^[A-Za-z0-9/+=]{40}$",
        confidence=0.92,
        documentation="AWS secret access key",
        priority=90,
    )
    # AWS Session Token – starts with "Fwo" (common for STS) and length ~ 500.
    register_pattern(
        provider="AWS",
        credential_type="Session Token",
        prefix="Fwo",
        confidence=0.90,
        documentation="AWS session token",
        priority=90,
    )
    # Azure Storage Account Key – 88 base64 chars.
    register_pattern(
        provider="Azure",
        credential_type="Storage Account Key",
        pattern=r"^[A-Za-z0-9+/=]{88}$",
        confidence=0.90,
        documentation="Azure storage account key",
        priority=90,
    )
    # Azure SAS token – contains "sv=" marker.
    register_pattern(
        provider="Azure",
        credential_type="SAS Token",
        pattern=r"sv=\d+&ss=\w+&srt=\w+&sp=\w+&se=\d{4}-\d{2}-\d{2}.*",
        confidence=0.88,
        documentation="Azure SAS token",
        priority=90,
    )
    # Azure Connection String – contains "DefaultEndpointsProtocol=".
    register_pattern(
        provider="Azure",
        credential_type="Connection String",
        pattern=r"DefaultEndpointsProtocol=.+;AccountName=.+;AccountKey=.+",
        confidence=0.87,
        documentation="Azure connection string",
        priority=90,
    )
    # GCP API Key – prefix "AIza".
    register_pattern(
        provider="GCP",
        credential_type="API Key",
        prefix="AIza",
        confidence=0.95,
        documentation="Google Cloud API key",
        priority=95,
    )
    # GCP Service Account JSON – starts with "{\"type\": \"service_account\"" (JSON). Use regex to detect typical start.
    register_pattern(
        provider="GCP",
        credential_type="Service Account JSON",
        pattern=r"^\{\s*\"type\"\s*:\s*\"service_account\"",
        confidence=0.85,
        documentation="GCP service account JSON key",
        priority=90,
    )
    # GitHub PAT – prefixes already existing, keep.
    register_pattern(
        provider="GitHub",
        credential_type="Personal Access Token",
        prefix="ghp_",
        confidence=0.96,
        documentation="GitHub PAT",
        priority=100,
    )
    # GitHub Fine-Grained PAT – prefix "github_pat_"
    register_pattern(
        provider="GitHub",
        credential_type="Fine-Grained PAT",
        prefix="github_pat_",
        confidence=0.96,
        documentation="GitHub fine-grained PAT",
        priority=100,
    )
    # GitLab PAT – prefix "glpat-"
    register_pattern(
        provider="GitLab",
        credential_type="Personal Access Token",
        prefix="glpat-",
        confidence=0.95,
        documentation="GitLab PAT",
        priority=100,
    )
    # Bitbucket token – prefix "BB-"
    register_pattern(
        provider="Bitbucket",
        credential_type="Access Token",
        prefix="BB-",
        confidence=0.90,
        documentation="Bitbucket token",
        priority=100,
    )
    # PostgreSQL URI – starts with "postgresql://" or "postgres://"
    register_pattern(
        provider="PostgreSQL",
        credential_type="URI",
        pattern=r"^postgres(?:ql)?://[^\s]+$",
        confidence=0.93,
        documentation="PostgreSQL connection URI",
        priority=95,
    )
    # MongoDB URI – starts with "mongodb://" or "mongodb+srv://"
    register_pattern(
        provider="MongoDB",
        credential_type="URI",
        pattern=r"^mongodb(?:\+srv)?://[^\s]+$",
        confidence=0.93,
        documentation="MongoDB connection URI",
        priority=95,
    )
    # MySQL URI – starts with "mysql://"
    register_pattern(
        provider="MySQL",
        credential_type="URI",
        pattern=r"^mysql://[^\s]+$",
        confidence=0.92,
        documentation="MySQL connection URI",
        priority=95,
    )
    # Redis URI – starts with "redis://" or "rediss://"
    register_pattern(
        provider="Redis",
        credential_type="URI",
        pattern=r"^redis(?:s)?://[^\s]+$",
        confidence=0.92,
        documentation="Redis connection URI",
        priority=95,
    )
    # JWT – already existing generic pattern; keep.
    register_pattern(
        provider="Generic",
        credential_type="JWT",
        pattern=r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$",
        confidence=0.90,
        documentation="JSON Web Token",
        priority=20,
    )
    # RSA Private Key – PEM header
    register_pattern(
        provider="RSA",
        credential_type="Private Key",
        prefix="-----BEGIN RSA PRIVATE KEY-----",
        confidence=0.95,
        documentation="RSA private key PEM",
        priority=30,
    )
    # RSA Public Key – PEM header
    register_pattern(
        provider="RSA",
        credential_type="Public Key",
        prefix="-----BEGIN PUBLIC KEY-----",
        confidence=0.94,
        documentation="RSA public key PEM",
        priority=30,
    )
    # PEM Certificate – prefix "-----BEGIN CERTIFICATE-----"
    register_pattern(
        provider="PEM",
        credential_type="Certificate",
        prefix="-----BEGIN CERTIFICATE-----",
        confidence=0.94,
        documentation="PEM certificate",
        priority=30,
    )
    # SSH Private Key – prefix "-----BEGIN OPENSSH PRIVATE KEY-----"
    register_pattern(
        provider="SSH",
        credential_type="Private Key",
        prefix="-----BEGIN OPENSSH PRIVATE KEY-----",
        confidence=0.94,
        documentation="SSH private key",
        priority=30,
    )
    # SSH Public Key – typical format starts with "ssh-rsa " or "ssh-ed25519 "
    register_pattern(
        provider="SSH",
        credential_type="Public Key",
        pattern=r"^(ssh-(rsa|ed25519|dss) )[A-Za-z0-9+/=]+(?: .*)?$",
        confidence=0.93,
        documentation="SSH public key",
        priority=30,
    )
    # Stripe secret key – existing pattern kept, add description.
    register_pattern(
        provider="Stripe",
        credential_type="API Key",
        prefix="sk_live_",
        confidence=0.97,
        rotation_recommendation="30‑Day Rotation",
        documentation="Stripe secret key",
        priority=100,
    )
    # Razorpay – prefix "rzp_live_"
    register_pattern(
        provider="Razorpay",
        credential_type="API Key",
        prefix="rzp_live_",
        confidence=0.95,
        documentation="Razorpay live key",
        priority=100,
    )
    # PayPal – prefix "A21-" (example) – using regex for typical pattern.
    register_pattern(
        provider="PayPal",
        credential_type="API Key",
        pattern=r"^A21-[A-Za-z0-9]{16}$",
        confidence=0.90,
        documentation="PayPal API key",
        priority=100,
    )
    # Slack Bot Token – prefix "xoxb-"
    register_pattern(
        provider="Slack",
        credential_type="Bot Token",
        prefix="xoxb-",
        confidence=0.95,
        documentation="Slack bot token",
        priority=100,
    )
    # Discord Token – pattern of three parts separated by '.'. First part is numeric user ID.
    register_pattern(
        provider="Discord",
        credential_type="Bot Token",
        pattern=r"^\d+\.[A-Za-z0-9_]+\.[A-Za-z0-9_-]+$",
        confidence=0.92,
        documentation="Discord bot token",
        priority=95,
    )
    # Telegram Bot Token – format "<digits>:<alphanumeric>"
    register_pattern(
        provider="Telegram",
        credential_type="Bot Token",
        pattern=r"^\d{9,10}:[A-Za-z0-9_-]{35}$",
        confidence=0.93,
        documentation="Telegram bot token",
        priority=95,
    )

    # End of built‑in patterns.

_load_builtin_patterns()


