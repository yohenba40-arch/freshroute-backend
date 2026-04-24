"""
app/db/base.py
──────────────
SQLAlchemy async engine + session factory.

We use asyncpg under the hood (PostgreSQL async driver).
Every FastAPI endpoint that needs a DB session gets one via
the `get_db` dependency injected by FastAPI's DI system.

The declarative Base is imported here so all models that
import from this module automatically register with Alembic.
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

# ── Engine ─────────────────────────────────────────────────────
# pool_size      : connections kept alive between requests
# max_overflow   : extra connections allowed when pool is full
# pool_pre_ping  : send a cheap "SELECT 1" before handing out a
#                  connection — catches stale connections after
#                  DB restarts without raising to the request handler
engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True,
    echo=settings.DEBUG,   # log SQL in dev, silent in prod
)

# ── Session factory ────────────────────────────────────────────
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,   # objects remain usable after commit
    autocommit=False,
    autoflush=False,
)


# ── Declarative Base ───────────────────────────────────────────
class Base(DeclarativeBase):
    """
    All ORM models inherit from this.
    Alembic's env.py imports `Base.metadata` to auto-generate
    migration scripts via `alembic revision --autogenerate`.
    """
    pass


# ── FastAPI dependency ─────────────────────────────────────────
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Yields a database session for the duration of a request.
    The session is always closed (and rolled back on error)
    when the request completes, even if an exception was raised.

    Usage in an endpoint:
        async def my_endpoint(db: AsyncSession = Depends(get_db)):
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()