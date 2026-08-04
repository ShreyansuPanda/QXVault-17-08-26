"""Deterministic rule definitions for the Risk Intelligence Engine.

All rules are simple, deterministic, and easy to audit.
"""

from __future__ import annotations

from typing import Dict, List

# Secret classification fallback mapping – not used directly in this simple implementation,
# but retained for future extensibility.
SECRET_TYPE_MAP: Dict[str, str] = {
    "api_key": "API_KEY",
    "password": "PASSWORD",
    "jwt": "JWT",
    "private_key": "PRIVATE_KEY",
    "ssh_key": "SSH_KEY",
    "certificate": "CERTIFICATE",
    "oauth_secret": "OAUTH_SECRET",
    "db_credential": "DATABASE_CREDENTIAL",
    "access_token": "ACCESS_TOKEN",
    "service_account": "SERVICE_ACCOUNT",
    "encryption_key": "ENCRYPTION_KEY",
    "signing_key": "SIGNING_KEY",
    "other": "OTHER",
}

# Threat tags derived from simple environment heuristics.
THREAT_TAGS: Dict[str, List[str]] = {
    "production": ["high_impact", "limited_access"],
    "development": ["low_impact", "wide_access"],
    "public": ["internet_facing"],
    "private": [],
}

# Risk factor definitions with weights – sum of weights should be 1.0 for simplicity.
RISK_FACTOR_DEFINITIONS = {
    "sensitivity": {"description": "How sensitive the secret is", "weight": 0.25},
    "exposure": {"description": "Exposure based on environment", "weight": 0.25},
    "business_impact": {"description": "Potential business impact", "weight": 0.20},
    "compliance": {"description": "Regulatory compliance relevance", "weight": 0.15},
    "availability": {"description": "Impact of loss on availability", "weight": 0.15},
}
