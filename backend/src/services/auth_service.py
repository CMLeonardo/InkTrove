from sqlalchemy.ext.asyncio import AsyncSession

from src.models.session import Session
from src.models.user import User
from src.services import password_service, rate_limit_service, session_service

_DUMMY_HASH = password_service.hash_password("dummy-password-for-timing-parity")


class InvalidCredentialsError(Exception):
    """E-mail ou senha invalidos (ou conta inexistente) - resposta 401 generica
    (FR-007). Nunca revela qual dos dois motivos causou a falha."""


class AccountLockedError(Exception):
    """Conta em periodo de bloqueio por tentativas consecutivas (FR-011) -
    resposta 429."""


async def login(
    db: AsyncSession,
    email: str,
    password: str,
    *,
    max_attempts: int,
    lockout_minutes: int,
    session_ttl_minutes: int,
) -> tuple[User, str]:
    """Orquestra rate limiting (transacional, via SELECT ... FOR UPDATE),
    verificacao de senha (Argon2id) e criacao de sessao (token hasheado).
    Nunca expoe password_hash nem o token em texto puro ao chamador alem do
    necessario para o Set-Cookie da rota.
    """
    user = await rate_limit_service.lock_user_for_login(db, email)

    if user is None:
        # Conta inexistente: verifica contra um hash descartavel para manter
        # tempo de resposta proximo ao caso de senha incorreta (mitigacao de
        # timing attack) sem revelar que o e-mail nao existe (FR-007).
        password_service.verify_password(password, _DUMMY_HASH)
        raise InvalidCredentialsError()

    if rate_limit_service.is_locked(user):
        raise AccountLockedError()

    if not password_service.verify_password(password, user.password_hash):
        await rate_limit_service.register_failed_attempt(
            db, user, max_attempts=max_attempts, lockout_minutes=lockout_minutes
        )
        raise InvalidCredentialsError()

    await rate_limit_service.register_successful_attempt(db, user)
    _, token = await session_service.create_session(db, user.id, session_ttl_minutes)
    return user, token


async def logout(db: AsyncSession, session: Session) -> None:
    await session_service.revoke_session(db, session)
