from urllib.parse import urlparse

from fastapi import Request


class CSRFValidationError(Exception):
    """Levantada quando Origin/Referer da requisicao mutavel nao corresponde a
    FRONTEND_ORIGIN. Tratamento fail-closed (plan.md secao Protecao CSRF).
    """


def _origin_from_referer(referer: str) -> str | None:
    parsed = urlparse(referer)
    if not parsed.scheme or not parsed.netloc:
        return None
    return f"{parsed.scheme}://{parsed.netloc}"


def validate_origin(request: Request, allowed_origin: str) -> None:
    """Valida o header Origin (com fallback para Referer) de uma requisicao
    mutavel contra a origem configurada do frontend. Ausencia ou divergencia
    de ambos os headers resulta em CSRFValidationError (fail-closed) - nunca
    trata a ausencia de header como implicitamente valida.
    """
    origin = request.headers.get("origin")
    candidate = origin

    if not candidate:
        referer = request.headers.get("referer")
        candidate = _origin_from_referer(referer) if referer else None

    if not candidate or candidate != allowed_origin:
        raise CSRFValidationError("Origin ou Referer ausente ou nao corresponde a origem esperada.")
