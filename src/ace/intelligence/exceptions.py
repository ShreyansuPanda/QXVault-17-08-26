"""Custom exception hierarchy for the Secret Intelligence Engine.
All exceptions inherit from :class:`IntelligenceError` so callers can catch
engine‑specific failures without masking unrelated errors.
"""

class IntelligenceError(Exception):
    """Base class for all intelligence‑engine errors."""

class PatternRegistrationError(IntelligenceError):
    """Raised when a fingerprint pattern cannot be registered."""

class AnalysisError(IntelligenceError):
    """Raised when a particular analysis stage fails unexpectedly."""
