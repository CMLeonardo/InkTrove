from fastapi import HTTPException, Request, status

from src.config import get_settings
from src.services.csrf_service import CSRFValidationError, validate_origin

settings = get_settings()


async def verify_csrf(request: Request) -> None:
    """Aplicada as rotas mutaveis (POST/PUT/PATCH/DELETE). Rejeita com 403
    (fail-closed) quando Origin/Referer estiver ausente ou nao corresponder a
    FRONTEND_ORIGIN - executada antes de qualquer outra logica de
    autenticacao/rate limiting (plan.md secao Protecao CSRF).
    """
    try:
        validate_origin(request, settings.frontend_origin)
    except CSRFValidationError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Origem da requisicao invalida."
        ) from None
