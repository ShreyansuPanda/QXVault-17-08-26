"""Tests for the configuration system.
"""

from __future__ import annotations

import os
import pathlib
import tempfile

import pytest

from ace.config import Settings
from ace.config import defaults


def test_default_settings() -> None:
    """When no env vars are set, defaults are used."""
    settings = Settings(_env_file=None)  # disable .env loading
    assert settings.app_name == defaults.APP_NAME
    assert settings.environment == defaults.ENVIRONMENT
    assert settings.log_level == defaults.LOG_LEVEL
    assert settings.log_format == defaults.LOG_FORMAT
    assert settings.default_crypto_algorithm == defaults.DEFAULT_CRYPTO_ALGORITHM
    assert settings.default_storage_provider == defaults.DEFAULT_STORAGE_PROVIDER
    assert settings.telemetry_enabled == defaults.TELEMETRY_ENABLED


def test_environment_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    """Environment variables with ACE_ prefix override defaults."""
    monkeypatch.setenv("ACE_APP_NAME", "TestApp")
    monkeypatch.setenv("ACE_ENVIRONMENT", "production")
    monkeypatch.setenv("ACE_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("ACE_TELEMETRY_ENABLED", "True")
    settings = Settings(_env_file=None)
    assert settings.app_name == "TestApp"
    assert settings.environment == "production"
    assert settings.log_level == "DEBUG"
    # Boolean parsing by Pydantic should convert string "True" to True
    assert settings.telemetry_enabled is True


def test_dotenv_loading(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Settings should load from a .env file in the working directory."""
    # Create a temporary .env file with ACE_ prefixed vars
    env_content = """ACE_APP_NAME=EnvApp\nACE_LOG_LEVEL=WARNING\n"""
    env_path = tmp_path / ".env"
    env_path.write_text(env_content)
    # Change cwd to tmp_path for the duration of this test
    monkeypatch.chdir(tmp_path)
    settings = Settings()
    assert settings.app_name == "EnvApp"
    assert settings.log_level == "WARNING"
