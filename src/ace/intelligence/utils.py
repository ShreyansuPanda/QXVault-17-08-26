"""Utility functions shared across SIE modules.
Only pure‑Python, stdlib helpers are used to keep the engine lightweight.
"""
import math
from collections import Counter
from typing import Iterable, Dict, Tuple

def shannon_entropy(data: str) -> float:
    """Calculate the Shannon entropy of *data*.
    Returns a value in the range ``0`` (no diversity) – ``log2(len(set))``.
    """
    if not data:
        return 0.0
    length = len(data)
    frequencies = Counter(data)
    entropy = -sum((count / length) * math.log2(count / length) for count in frequencies.values())
    return entropy

def char_distribution(data: str) -> Dict[str, float]:
    """Return a normalized frequency map for each character in *data*.
    The result sums to ``1.0`` (or ``0.0`` for empty strings).
    """
    length = len(data)
    if length == 0:
        return {}
    counts = Counter(data)
    return {ch: cnt / length for ch, cnt in counts.items()}

def ratio(data: str, predicate) -> float:
    """Generic ratio helper – *predicate* receives a character and returns
    ``True`` if it should be counted. Returns a float in ``[0, 1]``.
    """
    if not data:
        return 0.0
    matched = sum(1 for ch in data if predicate(ch))
    return matched / len(data)
