"""Test fixtures and configuration."""
import asyncio
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.main import create_app
from app.infrastructure.persistence.models import Base
from app.core.security import create_access_token, create_refresh_token, hash_password
from app.infrastructure.persistence.models.user import User
from app.infrastructure.persistence.models.dialogue import Scenario

# In-memory SQLite for tests (use aiosqlite)
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def test_engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    session_factory = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> User:
    user = User(
        email="test@dxx.com",
        password_hash=hash_password("test123"),
        display_name="Test User",
        cefr_level="B1",
    )
    db_session.add(user)
    await db_session.flush()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_scenario(db_session: AsyncSession) -> Scenario:
    scenario = Scenario(
        title="Coffee Shop Chat",
        title_cn="咖啡店对话",
        category="daily",
        cefr_level="B1",
        ai_role_desc="You are a barista at a coffee shop.",
        user_role_desc="You are a customer.",
        is_published=True,
    )
    db_session.add(scenario)
    await db_session.flush()
    await db_session.refresh(scenario)
    return scenario


@pytest_asyncio.fixture
async def async_client(test_engine, db_session) -> AsyncGenerator[AsyncClient, None]:
    app = create_app()

    # Override get_db dependency
    async def override_get_db():
        yield db_session

    app.dependency_overrides = {}

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest_asyncio.fixture
def auth_headers(test_user):
    """Headers with a valid JWT for test_user."""
    token = create_access_token(test_user.id)
    return {"Authorization": f"Bearer {token}"}
