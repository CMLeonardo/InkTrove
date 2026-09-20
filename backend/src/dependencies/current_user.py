from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import get_settings
from src.db.session import get_db
from src.models.session import Session
from src.models.user import User
from src.services import session_service

settings = get_settings()

_GENERIC_401_DETAIL = "Sessao invalida ou expirada."


async def get_current_session(
    db: AsyncSession = Depends(get_db),
    session_token: str | None = Cookie(default=None, alias=settings.session_cookie_name),
) -> tuple[Session, User]:
    """Unica autoridade de autenticacao do sistema: valida o cookie de sessao
    contra o PostgreSQL a cada requisicao (nunca confia apenas na presenca do
    cookie - ver plan.md secao Autoridade de autenticacao). Em caso de
    sucesso, renova a sessao (sliding expiration).
    """
    if not session_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=_GENERIC_401_DETAIL)

    result = await session_service.get_valid_session(db, session_token)
    if result is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=_GENERIC_401_DETAIL)

    session, user = result
    await session_service.touch_session(db, session, settings.session_ttl_minutes)
    return session, user


async def get_current_user(
    current: tuple[Session, User] = Depends(get_current_session),
) -> User:
    return current[1]
