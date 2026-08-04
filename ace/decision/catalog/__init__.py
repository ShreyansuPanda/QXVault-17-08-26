"""Catalog of reusable cryptographic execution profiles.

The profiles are immutable :class:`ace.models.CryptoExecutionProfile` instances
that describe complete encryption strategies.  They are *data only* – no
behaviour or decision logic is present.  The AdaptiveDecisionEngine will later
select one of these profiles based on risk, policy, secret type, etc.
"""

# Export the mapping of profile identifiers to CryptoExecutionProfile objects.
from .crypto_profiles import CRYPTO_PROFILES

__all__: list[str] = ["CRYPTO_PROFILES"]
