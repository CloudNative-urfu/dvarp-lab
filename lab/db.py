"""Фабрика движков SQLAlchemy: SQLite для тестов/разработки, PostgreSQL для прогонов."""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

SQLITE_TEST = "sqlite://"
PG_POOL_SIZE = 1
PG_MAX_OVERFLOW = 0
PG_CONNECTIONS_PER_STAND = 3 * (PG_POOL_SIZE + PG_MAX_OVERFLOW)


def make_engine(url: str, *, echo: bool = False) -> Engine:
    """Синхронный URL: postgresql+psycopg://... или sqlite:///path.db."""
    if url.startswith("sqlite"):
        return create_engine(url, echo=echo, future=True)
    return create_engine(
        url,
        echo=echo,
        future=True,
        pool_pre_ping=True,
        pool_size=PG_POOL_SIZE,
        max_overflow=PG_MAX_OVERFLOW,
    )


def is_postgres(engine: Engine) -> bool:
    return engine.dialect.name == "postgresql"
