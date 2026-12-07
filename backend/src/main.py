import logging

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.auth import router as auth_router
from src.api.clients import router as clients_router
from src.config import get_settings
from src.schemas.errors import ErrorResponse

settings = get_settings()
logger = logging.getLogger("inktrove")

app = FastAPI(title="InkTrove API", version="1.0.0")

# CORS restrito a origem do frontend configurada - nunca "*" (plan.md Constraints).
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    # exc.detail pode ser um dict ja estruturado (ex.: DuplicateWarningResponse,
    # com possible_duplicates) - nesse caso e enviado como esta; caso contrario
    # (o caso comum: uma mensagem simples), e envelopado no ErrorResponse unico
    # (Principio VIII).
    if isinstance(exc.detail, dict):
        content = exc.detail
    else:
        content = ErrorResponse(detail=str(exc.detail)).model_dump()
    return JSONResponse(status_code=exc.status_code, content=content)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    # Stack traces e detalhes internos NUNCA sao expostos ao cliente (Principio I, SC-003).
    logger.exception("Erro nao tratado em %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(detail="Erro interno. Tente novamente mais tarde.").model_dump(),
    )


app.include_router(auth_router, prefix="/api")
app.include_router(clients_router, prefix="/api")
