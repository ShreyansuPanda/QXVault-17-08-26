"""Connection verification utility for Neon PostgreSQL.

Creates an engine, connects to Neon, and executes SELECT 1.
Does not modify the database.
"""

from __future__ import annotations

import sys

from sqlalchemy import create_engine, text

from .config import get_settings


def check_connection() -> bool:
    """Verify database connection to Neon.

    Returns:
        True if connection successful, False otherwise.
    """
    settings = get_settings()
    database_url = settings.effective_database_url

    # Mask password in output
    masked_url = database_url
    if "@" in database_url:
        prefix, rest = database_url.split("@", 1)
        if ":" in prefix:
            user, _ = prefix.rsplit(":", 1)
            masked_url = f"{user}:***@{rest}"

    print(f"Testing connection to: {masked_url}")

    engine = create_engine(
        database_url,
        echo=False,
        pool_pre_ping=True,
        pool_recycle=3600,
        pool_size=1,
        max_overflow=0,
        future=True,
    )

    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            row = result.fetchone()
            if row and row[0] == 1:
                print("[OK] Connected successfully")
                return True
            else:
                print(f"[FAIL] Unexpected result: {row}")
                return False
    except Exception as e:
        print(f"[FAIL] Connection failed: {e}")
        return False
    finally:
        engine.dispose()


if __name__ == "__main__":
    success = check_connection()
    sys.exit(0 if success else 1)