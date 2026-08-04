"""Constants and simple helper data for the intelligence engine.
The values defined here are deliberately tiny – the engine is designed to be
extended by adding more patterns, rules, and heuristics without touching the
core pipeline.
"""

# Example confidence weights used by the ConfidenceEngine
WEIGHTS = {
    "fingerprint": 0.3,
    "encoding": 0.2,
    "entropy": 0.2,
    "metadata": 0.3,
}

# Minimum length for a secret to be considered for entropy analysis
MIN_SECRET_LENGTH = 8
