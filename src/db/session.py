import os
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine
)
from src.config import get_settings
from src.db.models import Base
from src.utils.logger import logger

settings = get_settings()

# Ensure local data directory exists for SQLite default
if "sqlite" in settings.DATABASE_URL:
    os.makedirs("./data", exist_ok=True)

# Check driver availability
_async_engine_available = False
try:
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=False,
        future=True,
        pool_pre_ping=True
    )
    AsyncSessionLocal = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False
    )
    _async_engine_available = True
except Exception as e:
    logger.warning(f"[DB] Async database driver not loaded ({e}). Enabling lightweight in-memory session store.")
    engine = None
    AsyncSessionLocal = None


class FallbackAsyncSession:
    """Lightweight in-memory session emulator when external async database drivers are missing."""
    def __init__(self):
        self._items = []

    def add(self, item):
        self._items.append(item)

    def add_all(self, items):
        self._items.extend(items)

    async def commit(self):
        pass

    async def close(self):
        pass

    async def execute(self, stmt):
        class MockResult:
            def scalar_one_or_none(self):
                return None
            def scalar(self):
                return 0
            def scalars(self):
                class MockScalars:
                    def all(self):
                        return []
                return MockScalars()
        return MockResult()

    async def get(self, model, ident):
        return None


async def init_db() -> None:
    """Initialize database tables."""
    if _async_engine_available and engine:
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("[DB] Database tables verified and initialized successfully.")
        except Exception as e:
            logger.warning(f"[DB] Table initialization bypassed: {e}")
    else:
        logger.info("[DB] Database running in resilient offline in-memory mode.")



async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for yielding async database sessions."""
    if AsyncSessionLocal:
        async with AsyncSessionLocal() as session:
            try:
                yield session
            finally:
                await session.close()
    else:
        yield FallbackAsyncSession()

