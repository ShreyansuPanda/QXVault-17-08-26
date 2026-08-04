'''Quality analysis module.
It determines how strong a secret is without performing any validation or provider
identification.
''' 

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

# Simple dictionary of common weak passwords – can be expanded later.
_WEAK_PASSWORDS = {
    "password",
    "password123",
    "admin",
    "admin123",
    "root",
    "qwerty",
    "123456",
    "letmein",
    "111111",
    "aaaaaa",
}

# Configurable placeholder keywords.
_PLACEHOLDER_KEYWORDS = {
    "changeme",
    "replace_me",
    "your_key_here",
    "secret",
    "password",
    "api_key",
    "example",
    "sample",
}

# Common test secrets that appear in development environments.
_COMMON_TEST_SECRETS = {
    "test123",
    "admin",
    "password123",
    "123456",
    "qwerty",
    "foobar",
    "dummy",
}

# Minimum length considered acceptable for a secret.
_LOW_LENGTH_THRESHOLD = 12

# Small set of dictionary words for heuristic detection.
_DICTIONARY_WORDS = {
    "apple",
    "banana",
    "orange",
    "login",
    "user",
    "access",
    "key",
    "token",
}

# Sequential patterns – a few common sequences.
_SEQ_PATTERNS = [
    "012345",
    "123456",
    "234567",
    "345678",
    "456789",
    "abcdef",
    "bcdefg",
    "cdefgh",
    "defghi",
    "efghij",
    "qwerty",
]

@dataclass(frozen=True)
class QualityAnalysis:
    """Result of the quality engine.
    ``quality_score`` – integer 0‑100.
    ``quality_level`` – human‑readable category.
    ``strengths`` / ``weaknesses`` – explanatory strings.
    ``randomness_score`` – normalized entropy‑based metric (0‑1).
    ``character_diversity`` – fraction of character classes present (0‑1).
    ``dictionary_match`` – true if a known weak password is detected.
    ``repeated_patterns`` – true if repeated characters are found.
    ``sequential_patterns`` – true if a known sequential pattern is found.
    """

    quality_score: int
    quality_level: str
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    randomness_score: float = 0.0
    character_diversity: float = 0.0
    dictionary_match: bool = False
    repeated_patterns: bool = False
    sequential_patterns: bool = False

class QualityEngine:
    """Analyzes secret strength using multiple heuristics.
    The implementation is deliberately straightforward – it can be replaced
    later by a machine‑learning model without changing the public API.
    """

    @staticmethod
    def _detect_dictionary(secret: str) -> bool:
        return secret.lower() in _WEAK_PASSWORDS

    @staticmethod
    def _is_placeholder(secret: str) -> bool:
        """Detect obvious placeholder values.

        Returns ``True`` if the secret matches any keyword in ``_PLACEHOLDER_KEYWORDS``.
        The comparison is case‑insensitive and ignores surrounding whitespace.
        """
        if not isinstance(secret, str):
            return False
        return secret.strip().lower() in _PLACEHOLDER_KEYWORDS

    @staticmethod
    def _is_common_test_secret(secret: str) -> bool:
        """Detect common development or test secrets.

        Returns ``True`` when the secret appears in ``_COMMON_TEST_SECRETS``.
        Comparison is case‑insensitive.
        """
        if not isinstance(secret, str):
            return False
        return secret.strip().lower() in _COMMON_TEST_SECRETS

    @staticmethod
    def _is_low_length(secret: str) -> bool:
        """Return ``True`` if the secret length is below ``_LOW_LENGTH_THRESHOLD``.
        """
        if not isinstance(secret, str):
            return False
        return len(secret) < _LOW_LENGTH_THRESHOLD

    @staticmethod
    def _has_repeated_patterns(secret: str) -> bool:
        """Detect repeated substrings (e.g., ``ababab`` or ``123123``).

        Returns ``True`` when a non‑trivial substring (length >= 2) repeats
        consecutively at least twice.
        """
        if not isinstance(secret, str):
            return False
        import re
        # Look for any group of 2+ characters repeated.
        return bool(re.search(r"(.{2,})\1+", secret))

    @staticmethod
    def _has_sequential_patterns(secret: str) -> bool:
        """Detect obvious sequential patterns.

        Checks for known ascending/descending numeric and alphabetic sequences as
        well as common keyboard patterns like ``qwerty``.
        """
        if not isinstance(secret, str):
            return False
        lower = secret.lower()
        # Use existing sequential patterns list.
        for pat in _SEQ_PATTERNS:
            if pat in lower:
                return True
        # Additional descending patterns.
        descending_patterns = [
            "987654", "876543", "765432", "654321",
            "zyxwvu", "yxwvut", "xwvuts", "wvutsr",
        ]
        for pat in descending_patterns:
            if pat in lower:
                return True
        return False

    @staticmethod
    def _has_dictionary_word(secret: str) -> bool:
        """Check if any word from ``_DICTIONARY_WORDS`` appears in the secret.
        """
        if not isinstance(secret, str):
            return False
        lower = secret.lower()
        for word in _DICTIONARY_WORDS:
            if word in lower:
                return True
        return False

    @staticmethod
    def _has_mixed_character_classes(secret: str) -> bool:
        """Return ``True`` if the secret contains a healthy mix of character classes.

        A healthy mix is defined as at least three of the four classes:
        uppercase, lowercase, digits, symbols.
        """
        if not isinstance(secret, str):
            return False
        classes = 0
        if any(c.islower() for c in secret):
            classes += 1
        if any(c.isupper() for c in secret):
            classes += 1
        if any(c.isdigit() for c in secret):
            classes += 1
        if any(not c.isalnum() for c in secret):
            classes += 1
        return classes >= 3

    @staticmethod
    def _is_machine_generated(secret: str) -> bool:
        """Heuristic to guess if a secret appears to be machine‑generated.

        Combines several simple checks: length, mixed character classes, and the
        absence of obvious human‑written patterns (placeholders, common test
        secrets, dictionary words, repeated or sequential patterns).
        """
        if not isinstance(secret, str):
            return False
        if len(secret) < 20:
            return False
        if not QualityEngine._has_mixed_character_classes(secret):
            return False
        if QualityEngine._is_placeholder(secret):
            return False
        if QualityEngine._is_common_test_secret(secret):
            return False
        if QualityEngine._has_dictionary_word(secret):
            return False
        if QualityEngine._has_repeated_patterns(secret):
            return False
        if QualityEngine._has_sequential_patterns(secret):
            return False
        return True

    @staticmethod
    def _detect_sequential(secret: str) -> bool:
        lower = secret.lower()
        for pat in _SEQ_PATTERNS:
            if pat in lower:
                return True
        return False

    @staticmethod
    def _detect_repeated(secret: str) -> bool:
        # Detect a character repeated 3 or more times consecutively.
        import re
        return bool(re.search(r"(.)\1{2,}", secret))

    @staticmethod
    def _character_classes(secret: str) -> int:
        classes = 0
        if any(c.islower() for c in secret):
            classes += 1
        if any(c.isupper() for c in secret):
            classes += 1
        if any(c.isdigit() for c in secret):
            classes += 1
        if any(not c.isalnum() for c in secret):
            classes += 1
        return classes

    @staticmethod
    def _map_score_to_level(score: int) -> str:
        if score <= 20:
            return "Very Weak"
        if score <= 40:
            return "Weak"
        if score <= 60:
            return "Moderate"
        if score <= 80:
            return "Strong"
        return "Excellent"

    def analyze(self, secret: str) -> QualityAnalysis:
        # Run helper checks.
        placeholder = self._is_placeholder(secret)
        common_test = self._is_common_test_secret(secret)
        low_length = self._is_low_length(secret)
        repeated = self._has_repeated_patterns(secret)
        sequential = self._has_sequential_patterns(secret)
        dict_word = self._has_dictionary_word(secret)
        mixed = self._has_mixed_character_classes(secret)
        machine = self._is_machine_generated(secret)

        # Character diversity as fraction of classes present (0-1).
        char_classes = self._character_classes(secret)
        character_diversity = char_classes / 4.0

        # Assemble strengths and weaknesses based on helper results.
        strengths: List[str] = []
        weaknesses: List[str] = []
        if mixed:
            strengths.append("Mixed character classes")
        if machine:
            strengths.append("Appears machine‑generated")
        if placeholder:
            weaknesses.append("Placeholder value detected")
        if common_test:
            weaknesses.append("Common test secret detected")
        if low_length:
            weaknesses.append("Low length secret")
        if repeated:
            weaknesses.append("Repeated patterns detected")
        if sequential:
            weaknesses.append("Sequential patterns detected")
        if dict_word:
            weaknesses.append("Dictionary word detected")
        if not mixed:
            weaknesses.append("Insufficient character class diversity")

        # Simple scoring: start from 100 and deduct points for each weakness.
        # Each weakness reduces the score by 15 points (arbitrary but deterministic).
        deduction_per_issue = 15
        total_deduction = deduction_per_issue * len(weaknesses)
        quality_score = max(0, 100 - total_deduction)
        quality_level = self._map_score_to_level(quality_score)

        # Populate QualityAnalysis.
        return QualityAnalysis(
            quality_score=quality_score,
            quality_level=quality_level,
            strengths=strengths,
            weaknesses=weaknesses,
            randomness_score=0.0,
            character_diversity=character_diversity,
            dictionary_match=dict_word,
            repeated_patterns=repeated,
            sequential_patterns=sequential,
        )
