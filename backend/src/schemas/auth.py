import uuid

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class UserResponse(BaseModel):
    """Nunca inclui password_hash, o token de sessao em texto puro, token_hash,
    nem qualquer outro campo interno de seguranca (Principio I e VIII).
    """

    id: uuid.UUID
    email: EmailStr
