"""Data models for QxVault dashboard.

These models mirror the JSON payloads returned by the REST API and are used
throughout the UI and service layer.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any

__all__: list[str] = ["Secret", "Metadata"]


def first_non_none(*values):
    """Return the first value that is not None.
    
    Preserves falsey values like 0, False, empty string.
    """
    for v in values:
        if v is not None:
            return v
    return None


@dataclass
class Metadata:
    """Metadata attached to a stored secret.

    The backend returns a rich ``StorageMetadata`` record that includes risk
    information, policy results, user labels, plus many adaptive-cryptography
    fields (classification, risk_score, crypto_profile, secondary_algorithm,
    rotation_days, encrypted_at, hybrid, etc.). This model captures those
    fields explicitly while still preserving an ``additional`` dictionary for
    any future keys.
    """

    # Core fields that existed before
    risk_level: Optional[str] = None
    policy_result: Optional[str] = None
    labels: Dict[str, Any] = field(default_factory=dict)
    additional: Dict[str, Any] = field(default_factory=dict)

    # New fields introduced by the backend StorageMetadata model
    classification: Optional[str] = None
    risk_score: Optional[float] = None
    crypto_profile: Optional[str] = None
    primary_algorithm: Optional[str] = None
    secondary_algorithm: Optional[str] = None
    hybrid: Optional[bool] = None
    rotation_days: Optional[int] = None
    encrypted_at: Optional[str] = None  # keep as raw string for display

    @staticmethod
    def from_dict(data: Dict) -> "Metadata":
        """Create a ``Metadata`` instance from the raw dict returned by the API.

        All fields that may appear in the backend ``StorageMetadata`` payload are
        extracted explicitly. Fields that are missing default to ``None``.
        Falls back to ``additional`` dict for backward compatibility.
        """
        additional = data.get("additional", {}) or {}
        
        # Core fields - check direct field first, then additional
        risk_level = first_non_none(data.get("risk_level"), additional.get("risk_level"))
        policy_result = first_non_none(data.get("policy_result"), additional.get("policy_result"))
        labels = data.get("labels", {}) or {}
        
        # Adaptive-cryptography fields - check direct field first, then additional
        classification = first_non_none(data.get("classification"), additional.get("classification"))
        risk_score = first_non_none(data.get("risk_score"), additional.get("risk_score"))
        crypto_profile = first_non_none(data.get("crypto_profile"), additional.get("crypto_profile"))
        primary_algorithm = first_non_none(data.get("primary_algorithm"), additional.get("primary_algorithm"))
        secondary_algorithm = first_non_none(data.get("secondary_algorithm"), additional.get("secondary_algorithm"))
        hybrid = first_non_none(data.get("hybrid"), additional.get("hybrid"))
        rotation_days = first_non_none(data.get("rotation_days"), additional.get("rotation_days"))
        encrypted_at = first_non_none(data.get("encrypted_at"), additional.get("encrypted_at"))
        
        return Metadata(
            risk_level=risk_level,
            policy_result=policy_result,
            labels=labels,
            additional=additional,
            classification=classification,
            risk_score=risk_score,
            crypto_profile=crypto_profile,
            primary_algorithm=primary_algorithm,
            secondary_algorithm=secondary_algorithm,
            hybrid=hybrid,
            rotation_days=rotation_days,
            encrypted_at=encrypted_at,
        )


@dataclass
class Secret:
    """Domain model for a secret as returned by the API.

    Field names match the ``SecretResponse`` schema defined in the backend.
    """

    secret_id: str
    name: str
    algorithm: str
    created_at: datetime
    updated_at: datetime
    metadata: Metadata

    @staticmethod
    def from_dict(data: Dict) -> "Secret":
        # Dates are ISO-8601 strings; convert to ``datetime``.
        created = datetime.fromisoformat(data["created_at"].replace("Z", "+00:00"))
        updated = datetime.fromisoformat(data["updated_at"].replace("Z", "+00:00"))
        metadata = Metadata.from_dict(data.get("metadata", {}))
        return Secret(
            secret_id=data["secret_id"],
            name=data["name"],
            algorithm=data["algorithm"],
            created_at=created,
            updated_at=updated,
            metadata=metadata,
        )