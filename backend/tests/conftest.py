import os
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

os.environ.setdefault(
    "DATABASE_URL", "postgresql+asyncpg://inktrove:inktrove@localhost:5432/inktrove_test"
)
os.environ.setdefault("FRONTEND_ORIGIN", "http://localhost:3000")
os.environ.setdefault("LOGIN_MAX_ATTEMPTS", "5")
os.environ.setdefault("LOGIN_LOCKOUT_MINUTES", "10")

from src.config import get_settings  # noqa: E402
from src.db.base import Base  # noqa: E402
from src.db.session import get_db  # noqa: E402
from src.main import app  # noqa: E402
from src.models import Session, User  # noqa: E402,F401
from src.services.password_service import hash_password  # noqa: E402

settings = get_settings()

DB_SKIP_REASON = (
    "PostgreSQL indisponivel neste ambiente de execucao - suba o container "
    "(docker/Dockerfile ou quickstart.md 'Setup') para rodar os testes que "
    "dependem do banco."
)


async def _db_reachable(engine: AsyncEngine) -> bool:
    try:
        async with engine.connect():
            return True
    except Exception:
        return False


@pytest_asyncio.fixture
async def db_engine() -> AsyncGenerator[AsyncEngine, None]:
    engine = create_async_engine(settings.database_url, connect_args={"timeout": 2})
    if not await _db_reachable(engine):
        await engine.dispose()
        pytest.skip(DB_SKIP_REASON)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    session_factory = async_sessionmaker(db_engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def _override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://testserver",
        headers={"origin": settings.frontend_origin},
    ) as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> User:
    user = User(
        email="tatuador@inktrove.local",
        password_hash=hash_password("Senha-Forte-123"),
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user
