'''Validation helper library – reusable structural format validators.

Each helper validates a single format and returns ``True`` if the ``secret``
conforms to the expected structure, otherwise ``False``.  All functions are
pure, offline, deterministic and never raise exceptions – any parsing error
is caught and results in ``False``.
'''  # noqa: D400

from __future__ import annotations

import base64
import binascii
import ipaddress
import json
import re
import urllib.parse
import uuid
from typing import Optional

# ---------------------------------------------------------------------------
# Base64 helpers
# ---------------------------------------------------------------------------

def _is_base64_alphabet(s: str) -> bool:
    """Check that *s* contains only characters allowed by standard Base64.

    The standard Base64 alphabet is ``A‑Z a‑z 0‑9 + /`` with optional ``=``
    padding characters.  Whitespace is not permitted – callers should strip it
    beforehand if desired.
    """
    # ``=`` may appear only as padding at the end; we validate that later.
    return re.fullmatch(r"[A-Za-z0-9+/]*={0,2}", s) is not None


def _validate_base64(secret: str) -> bool:
    """Validate a standard Base64‑encoded string.

    Requirements:
    - Only Base64 alphabet characters (A‑Z, a‑z, 0‑9, '+', '/', '=')
    - Correct padding (zero, one or two ``=`` at the end)
    - Decodes without error
    """
    if not isinstance(secret, str):
        return False
    # Strip surrounding whitespace – some inputs may contain newlines.
    s = secret.strip()
    if not _is_base64_alphabet(s):
        return False
    # Padding validation: length must be a multiple of 4.
    if len(s) % 4 != 0:
        return False
    try:
        base64.b64decode(s, validate=True)
        return True
    except Exception:
        return False


def _is_base64url_alphabet(s: str) -> bool:
    """Check that *s* contains only URL‑safe Base64 characters.

    URL‑safe Base64 uses ``-`` and ``_`` instead of ``+`` and ``/``.  Padding
    ``=`` is optional.
    """
    return re.fullmatch(r"[A-Za-z0-9\-_]*={0,2}", s) is not None


def _validate_base64url(secret: str) -> bool:
    """Validate a Base64URL‑encoded string.

    The function accepts optional padding.  It validates the alphabet and then
    attempts to decode using ``urlsafe_b64decode``.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    if not _is_base64url_alphabet(s):
        return False
    # Length after adding padding must be a multiple of 4.
    padding_needed = (4 - len(s) % 4) % 4
    s_padded = s + ("=" * padding_needed)
    try:
        base64.urlsafe_b64decode(s_padded)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Hexadecimal helper
# ---------------------------------------------------------------------------

def _validate_hex(secret: str) -> bool:
    """Validate that *secret* is a hex string with even length.

    ``binascii.unhexlify`` raises if the string contains non‑hex characters or
    has an odd number of digits.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    # ``unhexlify`` already checks for even length and valid characters.
    try:
        binascii.unhexlify(s)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# UUID helper
# ---------------------------------------------------------------------------

def _validate_uuid(secret: str) -> bool:
    """Validate that *secret* conforms to RFC 4122 UUID format.

    ``uuid.UUID`` accepts many representations (with or without hyphens).  For
    strict RFC validation we require the canonical 8‑4‑4‑4‑12 hyphenated form.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    # Quick format check – 36 characters with hyphens in the right places.
    if not re.fullmatch(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", s):
        return False
    try:
        uuid_obj = uuid.UUID(s)
        # Ensure the string round‑trips to the same canonical form.
        return str(uuid_obj) == s.lower()
    except Exception:
        return False


# ---------------------------------------------------------------------------
# JWT structural helper
# ---------------------------------------------------------------------------

def _validate_jwt(secret: str) -> bool:
    """Validate the structural format of a JSON Web Token.

    The token must consist of three ``.``‑separated sections.  The header and
    payload must be Base64URL‑decodable (JSON validation is optional for this
    helper; we only require successful decode).  The signature section must be
    Base64URL‑decodable as well.
    """
    if not isinstance(secret, str):
        return False
    parts = secret.strip().split('.')
    if len(parts) != 3:
        return False
    header, payload, signature = parts
    return all(_validate_base64url(part) for part in (header, payload, signature))


# ---------------------------------------------------------------------------
# PEM helper
# ---------------------------------------------------------------------------

def _validate_pem(secret: str) -> bool:
    """Validate that *secret* appears to be a PEM‑encoded block.

    The function checks for matching ``-----BEGIN <TYPE>-----`` and
    ``-----END <TYPE>-----`` delimiters.  No inspection of the inner base64 data is
    performed.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    begin_match = re.search(r"-----BEGIN ([A-Z ]+)-----", s)
    end_match = re.search(r"-----END ([A-Z ]+)-----", s)
    if not begin_match or not end_match:
        return False
    # The type (e.g., "CERTIFICATE", "RSA PRIVATE KEY") must match.
    return begin_match.group(1) == end_match.group(1)


# ---------------------------------------------------------------------------
# URL helper
# ---------------------------------------------------------------------------

def _validate_url(secret: str) -> bool:
    """Validate that *secret* is a well‑formed HTTP or HTTPS URL.

    ``urllib.parse.urlparse`` is used; the scheme must be ``http`` or ``https``
    and a network location (netloc) must be present.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    try:
        result = urllib.parse.urlparse(s)
        return result.scheme in {"http", "https"} and bool(result.netloc)
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Email helper
# ---------------------------------------------------------------------------

def _validate_email(secret: str) -> bool:
    """Validate email address syntax using a simple regular expression.

    The regex follows the classic RFC 5322‑compatible pattern for the local‑part
    and domain.  It deliberately avoids DNS lookups.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    # Minimal but practical email regex.
    email_regex = re.compile(
        r"^[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+"  # local part
        r"(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"  # dots in local part
        r"@"
        r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"  # domain
        r"[A-Za-z]{2,}$"
    )
    return email_regex.fullmatch(s) is not None


# ---------------------------------------------------------------------------
# Database URL helper
# ---------------------------------------------------------------------------

def _validate_database_url(secret: str) -> bool:
    """Validate common database connection URLs.

    Supported schemes: ``postgres``, ``mysql``, ``sqlite``, ``mongodb``,
    ``redis``, ``mssql``.  The function ensures the scheme is recognised and
    that any required components (netloc, path) are present.  It performs **no**
    network or driver interaction.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    try:
        parsed = urllib.parse.urlparse(s)
    except Exception:
        return False
    supported = {"postgres", "mysql", "sqlite", "mongodb", "redis", "mssql"}
    if parsed.scheme not in supported:
        return False
    # ``sqlite`` can be ``sqlite:///path`` (no netloc) or ``sqlite:///:memory:``.
    if parsed.scheme == "sqlite":
        # Path must not be empty.
        return bool(parsed.path)
    # For other schemes, netloc (host) is required.
    return bool(parsed.hostname)


# ---------------------------------------------------------------------------
# IP address helper
# ---------------------------------------------------------------------------

def _validate_ip_address(secret: str) -> bool:
    """Validate that *secret* is a syntactically correct IPv4 or IPv6 address.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    try:
        ipaddress.ip_address(s)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Provider‑specific secret validators
# ---------------------------------------------------------------------------

def _validate_aws_access_key(secret: str) -> bool:
    """Validate AWS access keys (AKIA* or ASIA*).

    - Prefix must be ``AKIA`` or ``ASIA``.
    - Exactly 20 characters total.
    - Only uppercase letters A‑Z and digits 0‑9.
    The function performs no network calls or secret verification.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    return bool(re.fullmatch(r"^(?:AKIA|ASIA)[A-Z0-9]{16}$", s))

def _validate_github_pat(secret: str) -> bool:
    """Validate GitHub Personal Access Tokens.

    Supported prefixes: ``ghp_`` or ``github_pat_``.
    After the prefix the token must consist of alphanumeric characters, hyphens
    or underscores and be at least 20 characters long.  No length exactness is
    enforced beyond this reasonable minimum.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    return bool(re.fullmatch(r"^(?:ghp_|github_pat_)[A-Za-z0-9_-]{20,}$", s))

def _validate_openai_key(secret: str) -> bool:
    """Validate OpenAI API keys.

    Prefix must be ``sk-``.  The remainder should be at least 32 alphanumeric
    characters (the typical key length).  No further verification is performed.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    return bool(re.fullmatch(r"^sk-[A-Za-z0-9]{32,}$", s))

def _validate_google_api_key(secret: str) -> bool:
    """Validate Google API keys.

    Prefix ``AIza`` followed by a minimum of 35 alphanumeric, hyphen or underscore
    characters (typical keys are 39 characters total).  Only structural checks are
    performed.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    return bool(re.fullmatch(r"^AIza[0-9A-Za-z_-]{35,}$", s))

def _validate_stripe_secret(secret: str) -> bool:
    """Validate Stripe secret keys.

    Supported prefixes: ``sk_live_`` or ``sk_test_``.
    After the prefix the key must contain at least 24 alphanumeric characters.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    return bool(re.fullmatch(r"^sk_(live|test)_[A-Za-z0-9]{24,}$", s))

def _validate_slack_token(secret: str) -> bool:
    """Validate Slack tokens (bot, user, app, or workspace tokens).

    Accepted prefixes: ``xoxb-``, ``xoxp-``, ``xoxa-``, ``xoxr-``.
    The remainder consists of hyphen‑separated numeric sections and a final
    alphanumeric payload.  The exact length varies; we simply ensure the overall
    pattern matches the typical token structure.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    # Simple pattern covering the common three‑part structure.
    return bool(re.fullmatch(r"^xox[abpr]-\d+-\d+-[A-Za-z0-9]+$", s))

def _validate_twilio_sid(secret: str) -> bool:
    """Validate Twilio Account SIDs.

    Must start with ``AC`` followed by 32 hexadecimal characters (total length
    34).  No external verification is performed.
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    return bool(re.fullmatch(r"^AC[0-9A-Fa-f]{32}$", s))

def _validate_generic_api_key(secret: str) -> bool:
    """Fallback validator for generic API keys.

    Heuristics:
    - Minimum length 20 characters.
    - Consists of printable ASCII characters excluding whitespace.
    - Contains at least one alphabetic character (to avoid pure numeric strings).
    """
    if not isinstance(secret, str):
        return False
    s = secret.strip()
    if len(s) < 20:
        return False
    # Printable ASCII without spaces.
    if not re.fullmatch(r"[!-~]+", s):
        return False
    # Ensure at least one letter.
    if not re.search(r"[A-Za-z]", s):
        return False
    return True

# Exported names – keep leading underscore to reflect internal use but expose
# for potential imports.
__all__ = [
    "_validate_base64",
    "_validate_base64url",
    "_validate_hex",
    "_validate_uuid",
    "_validate_jwt",
    "_validate_pem",
    "_validate_url",
    "_validate_email",
    "_validate_database_url",
    "_validate_ip_address",
    "_validate_aws_access_key",
    "_validate_github_pat",
    "_validate_openai_key",
    "_validate_google_api_key",
    "_validate_stripe_secret",
    "_validate_slack_token",
    "_validate_twilio_sid",
    "_validate_generic_api_key",
]

# ---------------------------------------------------------------------------
# Validation dispatcher (refactored – no monkey‑patching)
# ---------------------------------------------------------------------------

# Mapping from normalized secret type identifiers to validator callables.
# The key format is "<provider>_<credential_type>" lower‑cased, spaces replaced
# with underscores.  For generic validators the key is simply the credential type.
_VALIDATORS = {
    # Provider‑specific
    "aws_access_key": _validate_aws_access_key,
    "github_pat": _validate_github_pat,
    "openai_api_key": _validate_openai_key,
    "google_api_key": _validate_google_api_key,
    "stripe_secret": _validate_stripe_secret,
    "slack_token": _validate_slack_token,
    "twilio_sid": _validate_twilio_sid,
    # Generic structural validators – reuse existing helpers.
    "jwt": _validate_jwt,
    "uuid": _validate_uuid,
    "pem": _validate_pem,
    "base64": _validate_base64,
    "base64url": _validate_base64url,
    "hex": _validate_hex,
    "url": _validate_url,
    "email": _validate_email,
    "database_url": _validate_database_url,
    "ip_address": _validate_ip_address,
    # Generic API key validator – used only when explicitly classified as such.
    "generic_api_key": _validate_generic_api_key,
}


def _make_validator_key(provider: str | None, cred_type: str | None) -> str | None:
    """Create a lookup key for ``_VALIDATORS``.

    Returns ``None`` if either component is missing.  Provider and credential
    type are lower‑cased and spaces are replaced with underscores.
    """
    if not provider or not cred_type:
        return None
    prov = provider.lower().replace(" ", "_")
    ct = cred_type.lower().replace(" ", "_")
    return f"{prov}_{ct}"


def _get_validator(secret_type_key: str | None) -> callable | None:
    """Return the validator callable for *secret_type_key* or ``None``.
    """
    if secret_type_key is None:
        return None
    return _VALIDATORS.get(secret_type_key)


