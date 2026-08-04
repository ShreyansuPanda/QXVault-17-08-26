'''Fingerprint detection engine.
The engine iterates over the global ``PATTERN_REGISTRY`` and returns the best
matching :class:`SecretFingerprint`.  Matching criteria:
* If a pattern has a compiled regex, ``regex.search`` is used.
* If a pattern defines a ``prefix``, we check ``secret.startswith(prefix)``.
* If a pattern defines a ``suffix``, we check ``secret.endswith(suffix)``.
The highest confidence match wins; if multiple matches share the same
confidence the first registered pattern is chosen.
''' 

from __future__ import annotations

import dataclasses
from typing import List, Optional

from .types import SecretFingerprint
from .patterns import PATTERN_REGISTRY

class FingerprintEngine:
    """Stateless engine – methods are pure functions.
    ``detect`` returns a :class:`SecretFingerprint` (or a placeholder with
    ``confidence=0`` when nothing matches).
    """

    @staticmethod
    def _score_match(secret: str, pattern) -> tuple[bool, int, list[str]]:
        """Return (matched, score, matched_by) for a given pattern.

        Scoring weights (out of 100):
        * prefix match   – 40
        * regex match    – 40
        * suffix match   – 20
        * length check  – 10 (if both min/max constraints satisfied)
        * allowed chars – 10 (if all chars are in the allowed set)
        """
        score = 0
        matched_by: list[str] = []
        # Prefix
        if pattern.prefix and secret.startswith(pattern.prefix):
            score += 40
            matched_by.append("prefix")
        # Regex
        if pattern.regex and pattern.regex.search(secret):
            score += 40
            matched_by.append("regex")
        # Suffix
        if pattern.suffix and secret.endswith(pattern.suffix):
            score += 20
            matched_by.append("suffix")
        # Length constraints
        length_ok = True
        if getattr(pattern, "min_length", None) is not None:
            if len(secret) < pattern.min_length:  # type: ignore[arg-type]
                length_ok = False
        if getattr(pattern, "max_length", None) is not None:
            if len(secret) > pattern.max_length:  # type: ignore[arg-type]
                length_ok = False
        if length_ok and (getattr(pattern, "min_length", None) is not None or getattr(pattern, "max_length", None) is not None):
            score += 10
            matched_by.append("length")
        # Allowed character set
        if getattr(pattern, "allowed_chars", None):
            if all(ch in pattern.allowed_chars for ch in secret):
                score += 10
                matched_by.append("allowed_chars")
        matched = score > 0
        return matched, score, matched_by

    @classmethod
    def detect(cls, secret: str) -> SecretFingerprint:
        """Detect the most suitable fingerprint for *secret*.

        Returns a :class:`SecretFingerprint`. If no pattern matches, an empty
        fingerprint with zero confidence is returned (same as original behavior).
        """
        best: Optional[SecretFingerprint] = None
        best_conf = -1.0
        best_score = -1
        best_priority = -1
        for pat in PATTERN_REGISTRY:
            matched, score, matched_by = cls._score_match(secret, pat)
            if not matched:
                continue
            # Choose pattern with higher score, then higher priority, then higher confidence
            if (score > best_score) or (score == best_score and pat.priority > best_priority) or (
                score == best_score and pat.priority == best_priority and pat.confidence > best_conf
            ):
                best = SecretFingerprint(
                    provider=pat.provider,
                    credential_type=pat.credential_type,
                    confidence=pat.confidence,
                    details={
                        "rotation_recommendation": pat.rotation_recommendation or "",
                        "sensitivity": pat.sensitivity,

                        "matched_by": matched_by,
                        "match_score": score,
                        "pattern_confidence": pat.confidence,

                        "validation_required": pat.validation_required,
                        "encryption_preference": pat.encryption_preference,

                        "description": pat.description or "",
                    },
                )
                best_conf = pat.confidence
                best_score = score
                best_priority = pat.priority
        if best is None:
            # Return an empty fingerprint with zero confidence
            return SecretFingerprint()
        return best
