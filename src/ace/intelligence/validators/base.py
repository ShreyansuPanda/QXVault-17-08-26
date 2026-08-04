'''Base class for all provider‑specific validators.
Each validator must implement ``validate(secret)`` and return a
:class:`~ace.intelligence.validation_models.ValidationAnalysis` instance.
''' 

from __future__ import annotations

import abc

from ..validation_models import ValidationAnalysis

class BaseValidator(abc.ABC):
    """Abstract validator interface.
    Sub‑classes implement provider‑specific structural checks.
    """

    @abc.abstractmethod
    def validate(self, secret: str) -> ValidationAnalysis:
        """Validate *secret* and return a :class:`ValidationAnalysis`.
        Must be pure‑Python, no external calls.
        """
        raise NotImplementedError
