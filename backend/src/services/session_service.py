import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.session import Session
from src.models.user import User


def generate_token() -> str:
    """Token de sessao aleatorio com 256 bits de entropia (secrets.token_urlsafe).
    Nunca persistido diretamente - ver hash_token.
    """
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """SHA-256 hexadecimal do token. E o unico valor gravado em
    sessions.token_hash - um dump do banco nao expoe credenciais de sessao
    utilizaveis (plan.md secao Armazenamento do token de sessao).
    """
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


async def create_session(
    db: AsyncSession, user_id: uuid.UUID, ttl_minutes: int
) -> tuple[Session, str]:
    token = generate_token()
    now = datetime.now(UTC)
    session = Session(
        user_id=user_id,
        token_hash=hash_token(token),
        created_at=now,
        last_activity_at=now,
        expires_at=now + timedelta(minutes=ttl_minutes),
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session, token


async def get_valid_session(db: AsyncSession, token: str) -> tuple[Session, User] | None:
    """Condicao completa de sessao valida (data-model.md secao sessions):
    token encontrado AND revoked_at IS NULL AND now() < expires_at AND
    usuario existe AND usuario.is_active = true.
    """
    now = datetime.now(UTC)
    stmt = (
        select(Session, User)
        .join(User, Session.user_id == User.id)
        .where(
            Session.token_hash == hash_token(token),
            Session.revoked_at.is_(None),
            Session.expires_at > now,
            User.is_active.is_(True),
        )
    )
    result = await db.execute(stmt)
    row = result.first()
    return (row[0], row[1]) if row is not None else None


async def touch_session(db: AsyncSession, session: Session, ttl_minutes: int) -> None:
    """Sliding expiration: a cada requisicao autenticada valida,
    last_activity_at e expires_at sao renovados em uma unica atualizacao."""
    now = datetime.now(UTC)
    session.last_activity_at = now
    session.expires_at = now + timedelta(minutes=ttl_minutes)
    await db.commit()


async def revoke_session(db: AsyncSession, session: Session) -> None:
    """Logout: revoked_at = now(). A sessao passa a ser invalida
    imediatamente, independente de expires_at (FR-005)."""
    session.revoked_at = datetime.now(UTC)
    await db.commit()
