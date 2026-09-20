from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.user import User
from src.services import session_service


def test_generate_token_has_sufficient_entropy_and_is_unique() -> None:
    tokens = {session_service.generate_token() for _ in range(100)}
    assert len(tokens) == 100
    assert all(len(t) >= 32 for t in tokens)


def test_hash_token_is_deterministic_sha256() -> None:
    token = "exemplo-de-token"
    assert session_service.hash_token(token) == session_service.hash_token(token)
    assert len(session_service.hash_token(token)) == 64  # SHA-256 hex digest


@pytest.mark.asyncio
async def test_create_session_persists_only_the_hash(
    db_session: AsyncSession, test_user: User
) -> None:
    session, token = await session_service.create_session(db_session, test_user.id, ttl_minutes=120)

    assert session.token_hash == session_service.hash_token(token)
    assert session.token_hash != token


@pytest.mark.asyncio
async def test_validate_session_accepts_freshly_created_session(
    db_session: AsyncSession, test_user: User
) -> None:
    _, token = await session_service.create_session(db_session, test_user.id, ttl_minutes=120)

    result = await session_service.get_valid_session(db_session, token)

    assert result is not None
    found_session, found_user = result
    assert found_user.id == test_user.id


@pytest.mark.asyncio
async def test_validate_session_rejects_expired_session(
    db_session: AsyncSession, test_user: User
) -> None:
    session, token = await session_service.create_session(db_session, test_user.id, ttl_minutes=120)
    session.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    await db_session.commit()

    result = await session_service.get_valid_session(db_session, token)

    assert result is None


@pytest.mark.asyncio
async def test_touch_session_renews_sliding_expiration(
    db_session: AsyncSession, test_user: User
) -> None:
    session, token = await session_service.create_session(db_session, test_user.id, ttl_minutes=120)
    original_expires_at = session.expires_at

    session.last_activity_at = datetime.now(UTC) - timedelta(hours=1)
    session.expires_at = session.last_activity_at + timedelta(hours=2)
    await db_session.commit()

    await session_service.touch_session(db_session, session, ttl_minutes=120)

    assert session.expires_at > original_expires_at


@pytest.mark.asyncio
async def test_revoke_session_invalidates_regardless_of_expiry(
    db_session: AsyncSession, test_user: User
) -> None:
    session, token = await session_service.create_session(db_session, test_user.id, ttl_minutes=120)

    await session_service.revoke_session(db_session, session)

    result = await session_service.get_valid_session(db_session, token)
    assert result is None


@pytest.mark.asyncio
async def test_validate_session_rejects_inactive_user(
    db_session: AsyncSession, test_user: User
) -> None:
    _, token = await session_service.create_session(db_session, test_user.id, ttl_minutes=120)
    test_user.is_active = False
    await db_session.commit()

    result = await session_service.get_valid_session(db_session, token)

    assert result is None
