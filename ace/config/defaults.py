"""Default configuration values for ACE.

These constants are used as fall‑backs by :class:`ace.config.settings.Settings`
when environment variables are absent.  They are deliberately simple – the
focus of Sprint 1A is to provide a validated, immutable configuration surface.
"""

# General settings
APP_NAME: str = "QxVault ACE"
ENVIRONMENT: str = "development"

# Logging settings
LOG_LEVEL: str = "INFO"
LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Future crypto placeholders
DEFAULT_CRYPTO_ALGORITHM: str = "AES256_GCM"

# Future storage placeholders
DEFAULT_STORAGE_PROVIDER: str = "in_memory"

# Future telemetry placeholders
TELEMETRY_ENABLED: bool = False
