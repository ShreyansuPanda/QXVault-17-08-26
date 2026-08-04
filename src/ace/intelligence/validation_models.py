'''Data model for validation results.
The class is defined in its own module so that both the core ``validator.py``
and the individual provider validators can import it without creating circular
imports.  ``validator.py`` re‑exports the name to preserve the original public
API.
''' 

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

@dataclass(frozen=True)
class ValidationAnalysis:
    """Result of the validator.
    ``is_valid`` – overall boolean.
    ``provider`` – detected provider name or ``None``.
    ``secret_type`` – credential type reported by fingerprinting.
    ``validation_score`` – integer 0‑100 based on passed checks.
    ``confidence`` – 0‑1 confidence in the result.
    ``issues`` – list of strings describing validation failures.
    ``warnings`` – non‑critical concerns.
    ``validated_checks`` – list of strings for each passed check.
    """

    is_valid: bool
    provider: Optional[str] = None
    secret_type: Optional[str] = None
    validation_score: int = 0
    confidence: float = 0.0
    issues: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    validated_checks: List[str] = field(default_factory=list)
