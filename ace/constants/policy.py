"""Policy level enumeration.

Represents the strictness of security policies applied by ACE.
"""

from __future__ import annotations

from enum import Enum

__all__: list[str] = ["PolicyLevel"]


class PolicyLevel(str, Enum):
    """Policy strictness categories.

    * ``LENIENT`` – permissive, suitable for non‑production environments.
    * ``BALANCED`` – default production posture.
    * ``STRICT`` – maximal security, may impact performance.
    """

    LENIENT = "lenient"
    BALANCED = "balanced"
    STRICT = "strict"
