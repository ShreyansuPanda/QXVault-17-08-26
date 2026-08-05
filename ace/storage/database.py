"""SQLAlchemy database setup.

Provides engine, session factory, and declarative base.
Uses lru_cache for thread-safe singleton pattern.

Note: Base.metadata.create_all() is only for development.
Production schema management will use Alembic migrations.
"""

from __future__ import annotations

from contextlib import contextmanager
from functools import lru_cache
from typing import Generator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import get_settings


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Create and return the SQLAlchemy engine (singleton).

    Thread-safe due to lru_cache.

    Engine configuration for production PostgreSQL (Neon):
    - pool_pre_ping=True: Validates connections before use (prevents stale connections)
    - pool_recycle=3600: Recycle connections after 1 hour (Neon idle timeout handling)
    - pool_size=10: Base connection pool size
    - max_overflow=20: Allow up to 20 additional connections during bursts
    - future=True: Use SQLAlchemy 2.0 style (default in 2.0+)
    """
    settings = get_settings()
    return create_engine(
        settings.effective_database_url,
        echo=settings.sql_echo,
        pool_pre_ping=True,
        pool_recycle=3600,
        pool_size=10,
        max_overflow=20,
        future=True,
    )


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    """Create and return the session factory (singleton).

    Thread-safe due to lru_cache.
    """
    return sessionmaker(
        bind=get_engine(),
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )


@contextmanager
def get_session() -> Generator[Session, None, None]:
    """Provide a transactional scope around a series of operations."""
    session = get_session_factory()()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db() -> None:
    """Create all tables defined in ORM models.

    WARNING: Only for development/testing.
    Production schema management MUST use Alembic migrations.
    """
    Base.metadata.create_all(bind=get_engine())


def close_db() -> None:
    """Dispose of the engine connection pool and clear caches.

    Useful for testing to reset the singleton state.
    """
    get_engine.cache_clear()
    get_session_factory.cache_clear()
    engine = get_engine()
    engine.dispose()