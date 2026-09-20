import asyncio

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from src.models.user import User
from src.services import rate_limit_service

MAX_ATTEMPTS = 5
LOCKOUT_MINUTES = 10


@pytest.mark.asyncio
async def test_failed_attempt_increments_counter(db_session: AsyncSession, test_user: User) -> None:
    user = await rate_limit_service.lock_user_for_login(db_session, test_user.email)
    assert user is not None

    await rate_limit_service.register_failed_attempt(
        db_session, user, max_attempts=MAX_ATTEMPTS, lockout_minutes=LOCKOUT_MINUTES
    )

    assert user.failed_login_attempts == 1
    assert user.locked_until is None


@pytest.mark.asyncio
async def test_fifth_failure_locks_the_account(db_session: AsyncSession, test_user: User) -> None:
    user = await rate_limit_service.lock_user_for_login(db_session, test_user.email)
    for _ in range(MAX_ATTEMPTS):
        await rate_limit_service.register_failed_attempt(
            db_session, user, max_attempts=MAX_ATTEMPTS, lockout_minutes=LOCKOUT_MINUTES
        )

    assert user.failed_login_attempts == MAX_ATTEMPTS
    assert user.locked_until is not None
    assert rate_limit_service.is_locked(user) is True


@pytest.mark.asyncio
async def test_successful_attempt_resets_counters(
    db_session: AsyncSession, test_user: User
) -> None:
    user = await rate_limit_service.lock_user_for_login(db_session, test_user.email)
    await rate_limit_service.register_failed_attempt(
        db_session, user, max_attempts=MAX_ATTEMPTS, lockout_minutes=LOCKOUT_MINUTES
    )

    await rate_limit_service.register_successful_attempt(db_session, user)

    assert user.failed_login_attempts == 0
    assert user.locked_until is None


@pytest.mark.asyncio
async def test_concurrent_failed_attempts_do_not_undercount(
    db_engine: AsyncEngine, test_user: User
) -> None:
    """Valida plan.md secao Rate limiting transacional: duas tentativas falhas
    concorrentes para a mesma conta (cada uma com sua propria sessao/conexao,
    serializadas via SELECT ... FOR UPDATE) devem resultar em exatamente 2
    incrementos - nunca 1 por subcontagem via race condition.
    """
    session_factory = async_sessionmaker(db_engine, expire_on_commit=False)

    async def attempt() -> None:
        async with session_factory() as session:
            user = await rate_limit_service.lock_user_for_login(session, test_user.email)
            assert user is not None
            await asyncio.sleep(0.05)  # amplia a janela de corrida caso o lock nao funcione
            await rate_limit_service.register_failed_attempt(
                session, user, max_attempts=MAX_ATTEMPTS, lockout_minutes=LOCKOUT_MINUTES
            )

    await asyncio.gather(attempt(), attempt())

    async with session_factory() as verify_session:
        refreshed = await rate_limit_service.lock_user_for_login(verify_session, test_user.email)
        assert refreshed is not None
        assert refreshed.failed_login_attempts == 2
