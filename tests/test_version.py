"""Tests for the version module of ACE.
"""

from __future__ import annotations

import pytest

from ace.version import __version__, VersionInfo, VERSION_INFO


def test_version_string_matches_versioninfo() -> None:
    """The string version should reflect the VersionInfo components."""
    expected = f"{VERSION_INFO.major}.{VERSION_INFO.minor}.{VERSION_INFO.patch}-{VERSION_INFO.stage}"
    assert __version__ == expected


def test_versioninfo_fields() -> None:
    vi: VersionInfo = VERSION_INFO
    assert isinstance(vi.major, int)
    assert isinstance(vi.minor, int)
    assert isinstance(vi.patch, int)
    assert isinstance(vi.stage, str)
    # build may be None
    assert hasattr(vi, "build")
