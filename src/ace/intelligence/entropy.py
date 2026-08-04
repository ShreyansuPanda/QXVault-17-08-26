'''Entropy analysis module.
Computes a small set of statistical metrics that are useful for assessing the
quality of a secret.  The implementation is deliberately lightweight and does
not rely on third‑party libraries.
''' 

from __future__ import annotations

import string
from typing import Tuple

from .utils import shannon_entropy, ratio
from .types import EntropyAnalysis

class EntropyEngine:
    """Provides a single ``analyze`` method returning :class:`EntropyAnalysis`."""

    @staticmethod
    def analyze(secret: str) -> EntropyAnalysis:
        length = len(secret)
        entropy = shannon_entropy(secret)
        # Ratios – use utility ``ratio`` for each character class
        upper = ratio(secret, str.isupper)
        lower = ratio(secret, str.islower)
        digit = ratio(secret, str.isdigit)
        symbol = ratio(secret, lambda ch: ch in string.punctuation)
        # Detect obvious repeated sequences (e.g., "abcabcabc")
        repeated = False
        if length >= 6:
            # check for a substring that repeats at least 3 times consecutively
                for size in range(1, length // 3 + 1):
                    segment = secret[:size]
                    repeat = length // size
                    if repeat >= 3 and segment * repeat == secret[: repeat * size]:
                        repeated = True
                        break
        # Simple weak‑secret heuristic – low entropy and/or very short
        weak = entropy < 3.5 or length < 12
        return EntropyAnalysis(
            entropy=entropy,
            length=length,
            uppercase_ratio=upper,
            lowercase_ratio=lower,
            digit_ratio=digit,
            symbol_ratio=symbol,
            repeated_sequence=repeated,
            weak=weak,
        )
