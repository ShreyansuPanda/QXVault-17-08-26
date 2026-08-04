"""Configuration package for ACE.

Exports the :class:`Settings` model which aggregates all configuration
categories.  The package does **not** perform any side‑effects; loading is
triggered explicitly by the consumer.
"""

from .settings import Settings  # noqa: F401
