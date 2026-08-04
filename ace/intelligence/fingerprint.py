"""Forwarding shim to expose ``FingerprintEngine`` from the src package.
This allows external code to import ``ace.intelligence.fingerprint`` without
modifying the original implementation location.
"""

from src.ace.intelligence.fingerprint import FingerprintEngine

__all__ = ["FingerprintEngine"]
