from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import get_settings
from src.db.session import get_db
from src.dependencies.csrf import verify_csrf
from src.dependencies.current_user import get_current_session, get_current_user
from src.models.session import Session
from src.models.user import User
from src.schemas.auth import LoginRequest, UserResponse
from src.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])
settings = get_settings()

_GENERIC_401_DETAIL = "Credenciais invalidas."
_LOCKED_DETAIL = "Muitas tentativas de login. Tente novamente mais tarde."


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.session_cookie_name,
        value=token,
        max_age=settings.session_ttl_minutes * 60,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite=settings.session_cookie_samesite,
        path="/",
    )


def _clear_session_cookie(response: Response) -> None:
    response.delete_cookie(
        key=settings.session_cookie_name,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite=settings.session_cookie_samesite,
        path="/",
    )


@router.post("/login", response_model=UserResponse, dependencies=[Depends(verify_csrf)])
async def login(
    payload: LoginRequest, response: Response, db: AsyncSession = Depends(get_db)
) -> UserResponse:
    try:
        user, token = await auth_service.login(
            db,
            payload.email,
            payload.password,
            max_attempts=settings.login_max_attempts,
            lockout_minutes=settings.login_lockout_minutes,
            session_ttl_minutes=settings.session_ttl_minutes,
        )
    except auth_service.AccountLockedError:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=_LOCKED_DETAIL
        ) from None
    except auth_service.InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=_GENERIC_401_DETAIL
        ) from None

    _set_session_cookie(response, token)
    return UserResponse(id=user.id, email=user.email)


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse(id=current_user.id, email=current_user.email)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(verify_csrf)])
async def logout(
    response: Response,
    db: AsyncSession = Depends(get_db),
    current: tuple[Session, User] = Depends(get_current_session),
) -> None:
    session, _user = current
    await auth_service.logout(db, session)
    _clear_session_cookie(response)
