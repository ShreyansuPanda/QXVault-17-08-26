"""Risk level enumeration used throughout ACE.

The levels are ordered from least to most severe; they can be compared
numerically because ``Enum`` members expose their ``value`` attribute.
"""

from __future__ import annotations

from enum import Enum

__all__: list[str] = ["RiskLevel"]


class RiskLevel(str, Enum):
    """Discrete risk classifications.

    The string values align with configuration files and logging output.
    """

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
