import datetime
import uuid
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

ConsentStatus = Literal["pendente", "aceito", "recusado", "revogado"]

_BRAZILIAN_UF = {
    "AC",
    "AL",
    "AP",
    "AM",
    "BA",
    "CE",
    "DF",
    "ES",
    "GO",
    "MA",
    "MT",
    "MS",
    "MG",
    "PA",
    "PB",
    "PR",
    "PE",
    "PI",
    "RJ",
    "RN",
    "RS",
    "RO",
    "RR",
    "SC",
    "SP",
    "SE",
    "TO",
}


def _validate_state(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip().upper()
    if normalized not in _BRAZILIAN_UF:
        raise ValueError("Estado (UF) invalido.")
    return normalized


class ClientCreateRequest(BaseModel):
    full_name: str = Field(..., min_length=1)
    social_name: str | None = None
    birth_date: datetime.date | None = None
    phone: str | None = None
    whatsapp: str | None = None
    email: EmailStr | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    general_notes: str | None = None
    confirm_duplicate: bool = False

    @field_validator("full_name")
    @classmethod
    def _full_name_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Nome completo nao pode ser vazio.")
        return stripped

    @field_validator("birth_date")
    @classmethod
    def _birth_date_not_future(cls, value: datetime.date | None) -> datetime.date | None:
        if value is not None and value > datetime.date.today():
            raise ValueError("Data de nascimento nao pode ser no futuro.")
        return value

    @field_validator("state")
    @classmethod
    def _state_valid_uf(cls, value: str | None) -> str | None:
        return _validate_state(value)


class ClientUpdateRequest(BaseModel):
    """Todos os campos sao opcionais; apenas os enviados sao alterados (US5)."""

    full_name: str | None = Field(None, min_length=1)
    social_name: str | None = None
    birth_date: datetime.date | None = None
    phone: str | None = None
    whatsapp: str | None = None
    email: EmailStr | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    general_notes: str | None = None

    @field_validator("full_name")
    @classmethod
    def _full_name_not_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError("Nome completo nao pode ser vazio.")
        return stripped

    @field_validator("birth_date")
    @classmethod
    def _birth_date_not_future(cls, value: datetime.date | None) -> datetime.date | None:
        if value is not None and value > datetime.date.today():
            raise ValueError("Data de nascimento nao pode ser no futuro.")
        return value

    @field_validator("state")
    @classmethod
    def _state_valid_uf(cls, value: str | None) -> str | None:
        return _validate_state(value)


class ClientListItem(BaseModel):
    id: uuid.UUID
    full_name: str
    phone: str | None = None
    whatsapp: str | None = None
    email: str | None = None
    is_active: bool
    created_at: datetime.datetime


class ClientListPage(BaseModel):
    items: list[ClientListItem]
    total: int
    page: int
    page_size: int


class AnamnesisRequest(BaseModel):
    allergies: str | None = None
    skin_notes: str | None = None
    healing_notes: str | None = None
    medications: str | None = None
    other_notes: str | None = None


class AnamnesisResponse(AnamnesisRequest):
    updated_at: datetime.datetime


class ConsentRequest(BaseModel):
    status: ConsentStatus
    consented_at: datetime.datetime | None = None
    term_version: str | None = None
    note: str | None = None


class ConsentResponse(ConsentRequest):
    updated_at: datetime.datetime


class ClientDetailResponse(BaseModel):
    """Nunca expoe o modelo ORM diretamente (Principio VIII)."""

    id: uuid.UUID
    full_name: str
    social_name: str | None = None
    birth_date: datetime.date | None = None
    phone: str | None = None
    whatsapp: str | None = None
    email: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    general_notes: str | None = None
    is_active: bool
    created_at: datetime.datetime
    updated_at: datetime.datetime
    anamnesis: AnamnesisResponse | None = None
    consent: ConsentResponse | None = None


class DuplicateWarningResponse(BaseModel):
    detail: str
    possible_duplicates: list[ClientListItem]
