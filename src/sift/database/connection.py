"""Manage database connections and sessions."""

from sqlalchemy import URL
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from sift.config import Database


def create_database_url(config: Database) -> URL:
    """Build a PostgreSQL connection URL."""
    return URL.create(
        drivername="postgresql+psycopg",
        username=config.user,
        password=config.password,
        host=config.host,
        port=config.port,
        database=config.name,
    )


def create_engine(config: Database) -> AsyncEngine:
    """Create an asynchronous PostgreSQL engine."""
    return create_async_engine(create_database_url(config))


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Create a factory for asynchronous database sessions."""
    return async_sessionmaker(engine, expire_on_commit=False)
