from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.user import User


async def lock_user_for_login(db: AsyncSession, email: str) -> User | None:
    """Busca o usuario pelo e-mail normalizado (lowercase) e trava a linha com
    SELECT ... FOR UPDATE ate o proximo commit/rollback na mesma transacao,
    serializando tentativas concorrentes para a mesma conta e evitando a
    condicao de corrida read-modify-write no contador de tentativas
    (plan.md secao Rate limiting transacional).
    """
    normalized_email = email.strip().lower()
    stmt = select(User).where(func.lower(User.email) == normalized_email).with_for_update()
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


def is_locked(user: User) -> bool:
    if user.locked_until is None:
        return False
    return datetime.now(UTC) < user.locked_until


async def register_failed_attempt(
    db: AsyncSession, user: User, *, max_attempts: int, lockout_minutes: int
) -> None:
    """failed_login_attempts += 1; ao atingir max_attempts, locked_until =
    now() + lockout_minutes (FR-011)."""
    user.failed_login_attempts += 1
    if user.failed_login_attempts >= max_attempts:
        user.locked_until = datetime.now(UTC) + timedelta(minutes=lockout_minutes)
    await db.commit()


async def register_successful_attempt(db: AsyncSession, user: User) -> None:
    user.failed_login_attempts = 0
    user.locked_until = None
    await db.commit()
