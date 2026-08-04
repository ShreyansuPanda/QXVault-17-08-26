'''Encoding detection engine.
Detects common encodings such as JWT, Base64, Base64URL, Hex, UUID and JSON.
The engine returns an :class:`EncodingAnalysis` with a confidence score and
optional decoded payload for JWT.
''' 

from __future__ import annotations

import base64
import json
import re
import uuid
from typing import Optional, Dict

from .types import EncodingAnalysis
from typing import Optional, Dict, List, Any

_JWT_REGEX = re.compile(r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$")

# ---------------------------------------------------------------------------
# Result model for encoding detection – simple container, no logic.
# ---------------------------------------------------------------------------

_BASE64_REGEX = re.compile(r"^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$")
_HEX_REGEX = re.compile(r"^[0-9a-fA-F]+$")

class EncodingEngine:
    """Stateless detection of encodings.
    The ``detect`` method returns an :class:`EncodingAnalysis`.
    """

    @staticmethod
    def _is_base64(s: str) -> bool:
        # Remove whitespace and padding for quick check
        s_clean = s.strip().replace("\n", "")
        return bool(_BASE64_REGEX.fullmatch(s_clean))

    @staticmethod
    def _is_base64url(s: str) -> bool:
        # Base64URL uses '-' and '_' instead of '+' and '/'
        # Accept optional padding removed; length does not need to be multiple of 4.
        pattern = re.compile(r'^[A-Za-z0-9\-_]*$')
        s_clean = s.strip().replace("\n", "")
        return bool(pattern.fullmatch(s_clean))

    @staticmethod
    def _is_hex(s: str) -> bool:
        # Hex must have only hexadecimal digits and an even length
        s_clean = s.strip()
        return bool(_HEX_REGEX.fullmatch(s_clean)) and len(s_clean) % 2 == 0

    @staticmethod
    def _is_json(s: str) -> bool:
        try:
            json.loads(s)
            return True
        except Exception:
            return False

    @staticmethod
    def _is_pem(s: str) -> bool:
        # Detect common PEM headers
        pem_headers = [
            "-----BEGIN CERTIFICATE-----",
            "-----BEGIN PUBLIC KEY-----",
            "-----BEGIN PRIVATE KEY-----",
            "-----BEGIN RSA PRIVATE KEY-----",
            "-----BEGIN OPENSSH PRIVATE KEY-----",
        ]
        s_clean = s.strip()
        for header in pem_headers:
            if s_clean.startswith(header):
                return True
        return False

    @staticmethod
    def _is_jwt(s: str) -> bool:
        # JWT = three Base64URL parts separated by '.'
        parts = s.strip().split('.')
        if len(parts) != 3:
            return False
        return all(EncodingEngine._is_base64url(p) for p in parts)

    @staticmethod
    def _is_uuid(s: str) -> bool:
        try:
            uuid.UUID(s.strip())
            return True
        except Exception:
            return False


    @staticmethod
    def detect(secret: str) -> EncodingAnalysis:
        secret = secret.strip()
        # Order of checks follows specificity hierarchy
        if EncodingEngine._is_jwt(secret):
            # Confidence for JWT detection remains the same as before
            return EncodingAnalysis(encoding="JWT", confidence=0.95)
        elif EncodingEngine._is_hex(secret):
            return EncodingAnalysis(encoding="Hex", confidence=0.80)
        elif EncodingEngine._is_uuid(secret):
            return EncodingAnalysis(encoding="UUID", confidence=0.90)
        elif EncodingEngine._is_base64(secret):
            return EncodingAnalysis(encoding="Base64", confidence=0.85)
        elif EncodingEngine._is_json(secret):
            return EncodingAnalysis(encoding="JSON", confidence=0.70)
        else:
            return EncodingAnalysis(encoding=None, confidence=0.0)
