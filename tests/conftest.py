import asyncio
import pytest
from httpx import AsyncClient, ASGITransport
from src.main import app
from src.db.session import init_db


@pytest.fixture(scope="session")
def event_loop():
    """Create session-wide event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(autouse=True, scope="session")
async def setup_test_db():
    """Ensure database tables are ready before tests run."""
    await init_db()


@pytest.fixture
async def client():
    """Provide AsyncClient for testing FastAPI endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
