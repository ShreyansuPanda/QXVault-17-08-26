"""Scoring weights for each risk factor.

All weights sum to 1.0 and are deterministic.
"""

from __future__ import annotations

# Mapping of factor name to its weight (float between 0 and 1).
WEIGHTS = {
    "sensitivity": 0.25,
    "exposure": 0.25,
    "business_impact": 0.20,
    "compliance": 0.15,
    "availability": 0.15,
}
