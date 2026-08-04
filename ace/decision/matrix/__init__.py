"""Decision matrix package.

Provides static cryptographic profiles that represent the
recommended configuration for each risk tier.  The matrix itself
exposes simple selectors that return a :class:`CryptoExecutionProfile`
instance.  No evaluation logic is performed – this is purely a data
definition layer.
"""
