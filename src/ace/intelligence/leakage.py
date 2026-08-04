'''Leakage detection module.
Detects whether a secret string contains embedded or leaked sensitive
information (emails, URLs, IPs, credentials, etc.). All detection is performed
offline using regular expressions; no external calls are made.
''' 

from __future__ import annotations

import re
import urllib.parse
from dataclasses import dataclass, field
from typing import List, Tuple, Set

# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LeakageMatch:
    """Represents a single detected leakage item.
    ``match_type`` – human readable category (e.g. "Email", "URL").
    ``value`` – the exact substring that matched.
    ``start`` / ``end`` – character offsets in the original secret.
    ``description`` – short explanatory text.
    """
    match_type: str
    value: str
    start: int
    end: int
    description: str

@dataclass(frozen=True)
class LeakageAnalysis:
    """Result of the leakage detection engine.
    Existing boolean flags are kept for backward compatibility.
    ``matches`` provides a structured list of all detections.
    """

    contains_credentials: bool = False
    contains_connection_string: bool = False
    contains_database_url: bool = False
    contains_private_ip: bool = False
    contains_public_ip: bool = False
    contains_domain: bool = False
    contains_email: bool = False
    contains_url: bool = False
    contains_port: bool = False
    contains_bearer_token: bool = False
    contains_cookie: bool = False
    contains_environment_variable: bool = False
    detected_items: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    matches: List[LeakageMatch] = field(default_factory=list)

# ---------------------------------------------------------------------------
# Leakage engine implementation
# ---------------------------------------------------------------------------

class LeakageEngine:
    """Engine that scans a secret for embedded sensitive artifacts.
    Detects all occurrences of each pattern using ``finditer`` and returns a
    comprehensive ``LeakageAnalysis`` with detailed ``LeakageMatch`` entries.
    """

    # ---------------------------------------------------------------------
    # Regex patterns (compiled for performance)
    # ---------------------------------------------------------------------
    _EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
    _URL_RE = re.compile(r"https?://[^\s]+")
    _DOMAIN_RE = re.compile(r"\b(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}\b")
    _PRIVATE_IP_RE = re.compile(
        r"(?:10(?:\.\d{1,3}){3})|"
        r"(?:172\.(?:1[6-9]|2[0-9]|3[0-1])(?:\.\d{1,3}){2})|"
        r"(?:192\.168(?:\.\d{1,3}){2})"
    )
    _IP_RE = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d?\d)\b")
    _PORT_RE = re.compile(r":(\d{1,5})(?!\d)")
    _DB_CONN_RE = re.compile(r"\b(?:postgres|mysql|mongodb|redis|mssql|sqlite)://[^\s]*", re.IGNORECASE)
    _EMBEDDED_CRED_RE = re.compile(r"\b[\w.-]+:[\w.-]+@")
    _BEARER_RE = re.compile(r"\bBearer\s+[A-Za-z0-9._-]+", re.IGNORECASE)
    _COOKIE_RE = re.compile(r"(?:sessionid|csrftoken|cookie)=|Set-Cookie:\s*", re.IGNORECASE)
    _ENV_VAR_RE = re.compile(r"\b[A-Z_]{3,}=.+")

    def _add_match(self, matches: List[LeakageMatch], match_type: str, value: str, start: int, end: int, description: str):
        matches.append(LeakageMatch(match_type=match_type, value=value, start=start, end=end, description=description))

    # ---------------------------------------------------------------------
    # Semantic helpers – simple keyword based checks (no side effects)
    # ---------------------------------------------------------------------
    @staticmethod
    def _is_placeholder(secret: str) -> bool:
        """Detect obvious placeholder strings (case‑insensitive)."""
        placeholders = {
            "your_api_key",
            "your_key",
            "replace_me",
            "change_me",
            "insert_key",
            "insert_token",
            "api_key_here",
            "token_here",
        }
        lower = secret.lower()
        return any(word in lower for word in placeholders)

    @staticmethod
    def _is_example(secret: str) -> bool:
        """Detect generic example / documentation words (case‑insensitive)."""
        examples = {
            "example",
            "sample",
            "demo",
            "tutorial",
            "docs",
            "documentation",
        }
        lower = secret.lower()
        return any(word in lower for word in examples)

    @staticmethod
    def _is_test_secret(secret: str) -> bool:
        """Detect words that suggest a test or sandbox secret (case‑insensitive)."""
        test_words = {
            "test",
            "testing",
            "sandbox",
            "development",
            "dev",
            "staging",
        }
        lower = secret.lower()
        return any(word in lower for word in test_words)

    @staticmethod
    def _is_dummy(secret: str) -> bool:
        """Detect obviously fake or dummy values (case‑insensitive)."""
        dummy_words = {
            "dummy",
            "fake",
            "mock",
            "foobar",
            "lorem",
            "ipsum",
            "abc123",
            "123456",
            "password",
        }
        lower = secret.lower()
        return any(word in lower for word in dummy_words)

    @staticmethod
    def _has_leakage_indicator(secret: str) -> bool:
        """Return True if any semantic leakage helper reports a match."""
        return (
            LeakageEngine._is_placeholder(secret) or
            LeakageEngine._is_example(secret) or
            LeakageEngine._is_test_secret(secret) or
            LeakageEngine._is_dummy(secret)
        )

    def analyze(self, secret: str) -> LeakageAnalysis:
        # Containers for results
        detected_items: List[str] = []
        warnings: List[str] = []
        matches: List[LeakageMatch] = []
        occupied: Set[Tuple[int, int]] = set()  # spans already taken

        # Helper to avoid overlapping matches
        def is_free(start: int, end: int) -> bool:
            for s, e in occupied:
                if not (end <= s or start >= e):
                    return False
            return True

        # -----------------------------------------------------------------
        # 1. Database connection strings – parsed details
        # -----------------------------------------------------------------
        for m in self._DB_CONN_RE.finditer(secret):
            if not is_free(m.start(), m.end()):
                continue
            occupied.add((m.start(), m.end()))
            self._add_match(matches, "Database Connection String", m.group(), m.start(), m.end(), "Database connection string detected")
            detected_items.append("Database connection string detected")
            # Parse components using urllib.parse
            try:
                parsed = urllib.parse.urlparse(m.group())
                scheme = parsed.scheme or ""
                host = parsed.hostname or ""
                port = str(parsed.port) if parsed.port else ""
                db = parsed.path.lstrip('/') if parsed.path else ""
                username = parsed.username or ""
                desc_parts = []
                if scheme:
                    desc_parts.append(f"Scheme: {scheme}")
                if host:
                    desc_parts.append(f"Host: {host}")
                if port:
                    desc_parts.append(f"Port: {port}")
                if db:
                    desc_parts.append(f"Database: {db}")
                if username:
                    desc_parts.append(f"Username: {username}")
                description = ", ".join(desc_parts) if desc_parts else "Database connection string"
                # Update for detailed description in match
                matches[-1] = LeakageMatch(match_type="Database Connection String", value=m.group(), start=m.start(), end=m.end(), description=description)
            except Exception:
                pass

        # -----------------------------------------------------------------
        # 2. URLs (excluding those already captured as DB connection strings)
        # -----------------------------------------------------------------
        for m in self._URL_RE.finditer(secret):
            if not is_free(m.start(), m.end()):
                continue
            occupied.add((m.start(), m.end()))
            self._add_match(matches, "URL", m.group(), m.start(), m.end(), "URL detected")
            detected_items.append("URL detected")

        # -----------------------------------------------------------------
        # 3. Emails
        # -----------------------------------------------------------------
        for m in self._EMAIL_RE.finditer(secret):
            if not is_free(m.start(), m.end()):
                continue
            occupied.add((m.start(), m.end()))
            self._add_match(matches, "Email", m.group(), m.start(), m.end(), "Email address detected")
            detected_items.append("Email address detected")

        # -----------------------------------------------------------------
        # 4. Private IPv4
        # -----------------------------------------------------------------
        for m in self._PRIVATE_IP_RE.finditer(secret):
            if not is_free(m.start(), m.end()):
                continue
            occupied.add((m.start(), m.end()))
            self._add_match(matches, "Private IP", m.group(), m.start(), m.end(), "Private IP detected")
            detected_items.append("Private IP detected")
            warnings.append("Private network address detected")

        # -----------------------------------------------------------------
        # 5. Public IPv4 (exclude private ones)
        # -----------------------------------------------------------------
        for m in self._IP_RE.finditer(secret):
            if not is_free(m.start(), m.end()):
                continue
            ip = m.group()
            if self._PRIVATE_IP_RE.search(ip):
                continue
            occupied.add((m.start(), m.end()))
            self._add_match(matches, "Public IP", ip, m.start(), m.end(), "Public IP detected")
            detected_items.append("Public IP detected")

        # -----------------------------------------------------------------
        # 6. Domains (skip if part of a URL – already occupied)
        # -----------------------------------------------------------------
        for m in self._DOMAIN_RE.finditer(secret):
            if not is_free(m.start(), m.end()):
                continue
            occupied.add((m.start(), m.end()))
            self._add_match(matches, "Domain", m.group(), m.start(), m.end(), "Domain detected")
            detected_items.append("Domain detected")

        # -----------------------------------------------------------------
        # 7. Ports (" :<digits>" pattern)
        # -----------------------------------------------------------------
        for m in self._PORT_RE.finditer(secret):
            if not is_free(m.start(), m.end()):
                continue
            occupied.add((m.start(), m.end()))
            self._add_match(matches, "Port", m.group(1), m.start(), m.end(), "Port detected")
            detected_items.append("Port detected")

        # -----------------------------------------------------------------
        # 8. Embedded credentials (user:pass@)
        # -----------------------------------------------------------------
        for m in self._EMBEDDED_CRED_RE.finditer(secret):
            if not is_free(m.start(), m.end()):
                continue
            occupied.add((m.start(), m.end()))
            self._add_match(matches, "Embedded Credential", m.group(), m.start(), m.end(), "Embedded credentials detected")
            detected_items.append("Embedded credentials detected")
            warnings.append("Embedded credentials found inside the secret")

        # -----------------------------------------------------------------
        # 9. Bearer tokens
        # -----------------------------------------------------------------
        for m in self._BEARER_RE.finditer(secret):
            if not is_free(m.start(), m.end()):
                continue
            occupied.add((m.start(), m.end()))
            self._add_match(matches, "Bearer Token", m.group(), m.start(), m.end(), "Bearer token detected")
            detected_items.append("Bearer token detected")
            warnings.append("Bearer token exposed in plaintext")

        # -----------------------------------------------------------------
        # 10. Cookies
        # -----------------------------------------------------------------
        for m in self._COOKIE_RE.finditer(secret):
            if not is_free(m.start(), m.end()):
                continue
            occupied.add((m.start(), m.end()))
            self._add_match(matches, "Cookie", m.group(), m.start(), m.end(), "Cookie detected")
            detected_items.append("Cookie detected")

        # -----------------------------------------------------------------
        # 11. Environment variable assignments
        # -----------------------------------------------------------------
        for m in self._ENV_VAR_RE.finditer(secret):
            if not is_free(m.start(), m.end()):
                continue
            occupied.add((m.start(), m.end()))
            self._add_match(matches, "Environment Variable", m.group(), m.start(), m.end(), "Environment variable assignment detected")
            detected_items.append("Environment variable assignment detected")
            warnings.append("Potential environment variable may contain secret")

        # Semantic leakage detection – add entries for identified indicators
        if self._is_placeholder(secret):
            detected_items.append("Placeholder Secret")
            warnings.append("Placeholder value detected")
        if self._is_example(secret):
            detected_items.append("Example Secret")
            warnings.append("Documentation example detected")
        if self._is_test_secret(secret):
            detected_items.append("Test Secret")
            warnings.append("Test credential detected")
        if self._is_dummy(secret):
            detected_items.append("Dummy Secret")
            warnings.append("Dummy credential detected")
        # Populate boolean flags for backward compatibility
        flag_map = {
            "contains_credentials": any(m.match_type == "Embedded Credential" for m in matches),
            "contains_connection_string": any(m.match_type == "Database Connection String" for m in matches),
            "contains_database_url": any(m.match_type == "Database Connection String" for m in matches),
            "contains_private_ip": any(m.match_type == "Private IP" for m in matches),
            "contains_public_ip": any(m.match_type == "Public IP" for m in matches),
            "contains_domain": any(m.match_type == "Domain" for m in matches),
            "contains_email": any(m.match_type == "Email" for m in matches),
            "contains_url": any(m.match_type == "URL" for m in matches),
            "contains_port": any(m.match_type == "Port" for m in matches),
            "contains_bearer_token": any(m.match_type == "Bearer Token" for m in matches),
            "contains_cookie": any(m.match_type == "Cookie" for m in matches),
            "contains_environment_variable": any(m.match_type == "Environment Variable" for m in matches),
        }

        return LeakageAnalysis(
            contains_credentials=flag_map["contains_credentials"],
            contains_connection_string=flag_map["contains_connection_string"],
            contains_database_url=flag_map["contains_database_url"],
            contains_private_ip=flag_map["contains_private_ip"],
            contains_public_ip=flag_map["contains_public_ip"],
            contains_domain=flag_map["contains_domain"],
            contains_email=flag_map["contains_email"],
            contains_url=flag_map["contains_url"],
            contains_port=flag_map["contains_port"],
            contains_bearer_token=flag_map["contains_bearer_token"],
            contains_cookie=flag_map["contains_cookie"],
            contains_environment_variable=flag_map["contains_environment_variable"],
            detected_items=detected_items,
            warnings=warnings,
            matches=matches,
        )
