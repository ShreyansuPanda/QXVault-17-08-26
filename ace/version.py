"""Version information for the ACE package.

Only static data is defined – no runtime logic or I/O is performed.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__: list[str] = ["__version__", "VersionInfo", "VERSION_INFO"]

# Semantic version string used by packaging tools.
__version__: str = "2.0.0-alpha"


@dataclass(frozen=True, slots=True)
class VersionInfo:
    """Immutable container describing the detailed version components.

    Attributes:
        major:   Major version number.
        minor:   Minor version number.
        patch:   Patch version number.
        stage:   Pre‑release stage identifier (e.g., "alpha", "beta", "rc").
        build:   Optional build metadata.
    """

    major: int
    minor: int
    patch: int
    stage: str
    build: str | None = None


# Explicit instance matching the package version.
VERSION_INFO = VersionInfo(major=2, minor=0, patch=0, stage="alpha")
