import re
import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.client import Client
from src.models.client_anamnesis import ClientAnamnesis
from src.models.client_consent import ClientConsent
from src.schemas.client import (
    AnamnesisRequest,
    ClientCreateRequest,
    ClientUpdateRequest,
    ConsentRequest,
)

_DIGITS_RE = re.compile(r"\D+")


class DuplicateFoundError(Exception):
    """Levantada por create_client quando ha possivel duplicidade (FR-023) e
    confirm_duplicate=False. Carrega os clientes possivelmente duplicados.
    """

    def __init__(self, possible_duplicates: list[Client]) -> None:
        self.possible_duplicates = possible_duplicates
        super().__init__("Possivel cliente duplicado encontrado.")


class ClientNotFoundError(Exception):
    """Levantada quando um client_id nao corresponde a nenhum cliente existente
    (FR-022)."""


def _normalize_text(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip().lower()
    return normalized or None


def _normalize_digits(value: str | None) -> str | None:
    if value is None:
        return None
    digits = _DIGITS_RE.sub("", value)
    return digits or None


async def check_possible_duplicate(
    db: AsyncSession,
    *,
    full_name: str | None,
    phone: str | None,
    whatsapp: str | None,
    email: str | None,
) -> list[Client]:
    """Verifica full_name/phone/whatsapp/email normalizados contra TODOS os
    clientes, ativos e inativos (research.md item 2). Comparacao exata
    (lower/trim para nome e e-mail; apenas digitos para telefone/whatsapp).
    """
    conditions = []

    normalized_name = _normalize_text(full_name)
    if normalized_name:
        conditions.append(func.lower(func.trim(Client.full_name)) == normalized_name)

    normalized_email = _normalize_text(email)
    if normalized_email:
        conditions.append(func.lower(func.trim(Client.email)) == normalized_email)

    normalized_phone = _normalize_digits(phone)
    if normalized_phone:
        conditions.append(func.regexp_replace(Client.phone, r"\D", "", "g") == normalized_phone)

    normalized_whatsapp = _normalize_digits(whatsapp)
    if normalized_whatsapp:
        conditions.append(
            func.regexp_replace(Client.whatsapp, r"\D", "", "g") == normalized_whatsapp
        )

    if not conditions:
        return []

    result = await db.execute(select(Client).where(or_(*conditions)))
    return list(result.scalars().all())


async def create_client(db: AsyncSession, data: ClientCreateRequest) -> Client:
    """Cria um cliente com is_active=true (FR-001). Antes de criar, verifica
    possivel duplicidade (FR-023); se encontrada e confirm_duplicate=False,
    levanta DuplicateFoundError sem criar o registro.
    """
    if not data.confirm_duplicate:
        duplicates = await check_possible_duplicate(
            db,
            full_name=data.full_name,
            phone=data.phone,
            whatsapp=data.whatsapp,
            email=data.email,
        )
        if duplicates:
            raise DuplicateFoundError(duplicates)

    client = Client(
        full_name=data.full_name,
        social_name=data.social_name,
        birth_date=data.birth_date,
        phone=data.phone,
        whatsapp=data.whatsapp,
        email=data.email,
        address=data.address,
        city=data.city,
        state=data.state,
        general_notes=data.general_notes,
    )
    db.add(client)
    await db.commit()
    await db.refresh(client)
    return client


async def list_clients(
    db: AsyncSession, *, q: str | None, page: int, page_size: int
) -> tuple[list[Client], int]:
    """Lista clientes ativos (FR-004), com pesquisa opcional por nome,
    telefone ou e-mail: correspondencia parcial e case-insensitive via ILIKE
    (research.md item 5). q vazio/ausente retorna a listagem padrao completa
    de ativos (FR-005). Paginado (research.md item 6).
    """
    filters = [Client.is_active.is_(True)]

    term = q.strip() if q else None
    if term:
        pattern = f"%{term}%"
        filters.append(
            or_(
                Client.full_name.ilike(pattern),
                Client.phone.ilike(pattern),
                Client.whatsapp.ilike(pattern),
                Client.email.ilike(pattern),
            )
        )

    total_result = await db.execute(select(func.count()).select_from(Client).where(*filters))
    total = total_result.scalar_one()

    result = await db.execute(
        select(Client)
        .where(*filters)
        .order_by(Client.full_name)
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(result.scalars().all()), total


async def get_client(db: AsyncSession, client_id: uuid.UUID) -> Client:
    """Busca a ficha completa do cliente (FR-006), com anamnese/consentimento
    relacionados, mesmo se o cliente estiver inativo (FR-007). Levanta
    ClientNotFoundError se nao existir (FR-022).
    """
    result = await db.execute(select(Client).where(Client.id == client_id))
    client = result.scalar_one_or_none()
    if client is None:
        raise ClientNotFoundError()
    return client


async def update_client(
    db: AsyncSession, client_id: uuid.UUID, data: ClientUpdateRequest
) -> Client:
    """Atualiza somente os campos enviados em ClientUpdateRequest (US4/US5,
    FR-008, FR-013). Levanta ClientNotFoundError se o cliente nao existir.
    """
    client = await get_client(db, client_id)

    updates = data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(client, field, value)

    await db.commit()
    await db.refresh(client)
    return client


async def upsert_anamnesis(
    db: AsyncSession, client_id: uuid.UUID, data: AnamnesisRequest
) -> ClientAnamnesis:
    """Cria o registro 1:1 se nao existir, ou substitui integralmente os
    valores atuais - sem historico (FR-011, FR-014). Levanta
    ClientNotFoundError se o cliente nao existir.
    """
    client = await get_client(db, client_id)

    if client.anamnesis is None:
        anamnesis = ClientAnamnesis(client_id=client.id, **data.model_dump())
        db.add(anamnesis)
    else:
        anamnesis = client.anamnesis
        for field, value in data.model_dump().items():
            setattr(anamnesis, field, value)

    await db.commit()
    await db.refresh(anamnesis)
    return anamnesis


async def upsert_consent(
    db: AsyncSession, client_id: uuid.UUID, data: ConsentRequest
) -> ClientConsent:
    """Cria o registro 1:1 se nao existir, ou substitui integralmente o
    estado atual - sem historico (FR-012, FR-018). Levanta
    ClientNotFoundError se o cliente nao existir.
    """
    client = await get_client(db, client_id)

    if client.consent is None:
        consent = ClientConsent(client_id=client.id, **data.model_dump())
        db.add(consent)
    else:
        consent = client.consent
        for field, value in data.model_dump().items():
            setattr(consent, field, value)

    await db.commit()
    await db.refresh(consent)
    return consent


async def deactivate_client(db: AsyncSession, client_id: uuid.UUID) -> Client:
    """Marca o cliente como inativo, sem apagar nenhum dado (FR-009).
    Idempotente: nao gera erro se ja estiver inativo.
    """
    client = await get_client(db, client_id)
    client.is_active = False
    await db.commit()
    await db.refresh(client)
    return client


async def activate_client(db: AsyncSession, client_id: uuid.UUID) -> Client:
    """Reativa o cliente sem alterar nem remover nenhum dado (FR-019).
    Idempotente: nao gera erro se ja estiver ativo.
    """
    client = await get_client(db, client_id)
    client.is_active = True
    await db.commit()
    await db.refresh(client)
    return client
