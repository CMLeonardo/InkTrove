from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """Formato estruturado unico de erro (Principio VIII). Nunca inclui stack
    traces ou detalhes internos - apenas uma mensagem generica e segura.
    """

    detail: str = Field(..., description="Mensagem generica e segura para exibicao ao usuario.")
