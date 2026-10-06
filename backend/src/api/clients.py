import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import get_db
from src.dependencies.csrf import verify_csrf
from src.dependencies.current_user import get_current_user
from src.models.client import Client
from src.models.client_anamnesis import ClientAnamnesis
from src.models.client_consent import ClientConsent
from src.models.user import User
from src.schemas.client import (
    AnamnesisRequest,
    AnamnesisResponse,
    ClientCreateRequest,
    ClientDetailResponse,
    ClientListItem,
    ClientListPage,
    ClientUpdateRequest,
    ConsentRequest,
    ConsentResponse,
    DuplicateWarningResponse,
)
from src.services import client_service

router = APIRouter(prefix="/clients", tags=["clients"])

_NOT_FOUND_DETAIL = "Cliente nao encontrado."


def _anamnesis_response(anamnesis: ClientAnamnesis | None) -> AnamnesisResponse | None:
    if anamnesis is None:
        return None
    return AnamnesisResponse(
        allergies=anamnesis.allergies,
        skin_notes=anamnesis.skin_notes,
        healing_notes=anamnesis.healing_notes,
        medications=anamnesis.medications,
        other_notes=anamnesis.other_notes,
        updated_at=anamnesis.updated_at,
    )


def _consent_response(consent: ClientConsent | None) -> ConsentResponse | None:
    if consent is None:
        return None
    return ConsentResponse(
        status=consent.status,
        consented_at=consent.consented_at,
        term_version=consent.term_version,
        note=consent.note,
        updated_at=consent.updated_at,
    )


def _detail_response(client: Client) -> ClientDetailResponse:
    return ClientDetailResponse(
        id=client.id,
        full_name=client.full_name,
        social_name=client.social_name,
        birth_date=client.birth_date,
        phone=client.phone,
        whatsapp=client.whatsapp,
        email=client.email,
        address=client.address,
        city=client.city,
        state=client.state,
        general_notes=client.general_notes,
        is_active=client.is_active,
        created_at=client.created_at,
        updated_at=client.updated_at,
        anamnesis=_anamnesis_response(client.anamnesis),
        consent=_consent_response(client.consent),
    )


def _list_item(client: Client) -> ClientListItem:
    return ClientListItem(
        id=client.id,
        full_name=client.full_name,
        phone=client.phone,
        whatsapp=client.whatsapp,
        email=client.email,
        is_active=client.is_active,
        created_at=client.created_at,
    )


@router.post(
    "",
    response_model=ClientDetailResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf)],
)
async def create_client(
    payload: ClientCreateRequest,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> ClientDetailResponse:
    try:
        client = await client_service.create_client(db, payload)
    except client_service.DuplicateFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=DuplicateWarningResponse(
                detail="Possivel cliente duplicado encontrado.",
                possible_duplicates=[_list_item(c) for c in exc.possible_duplicates],
            ).model_dump(mode="json"),
        ) from None
    return _detail_response(client)


@router.get("", response_model=ClientListPage)
async def list_clients(
    q: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> ClientListPage:
    clients, total = await client_service.list_clients(db, q=q, page=page, page_size=page_size)
    return ClientListPage(
        items=[_list_item(c) for c in clients], total=total, page=page, page_size=page_size
    )


@router.get("/{client_id}", response_model=ClientDetailResponse)
async def get_client(
    client_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> ClientDetailResponse:
    try:
        client = await client_service.get_client(db, client_id)
    except client_service.ClientNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=_NOT_FOUND_DETAIL
        ) from None
    return _detail_response(client)


@router.patch(
    "/{client_id}", response_model=ClientDetailResponse, dependencies=[Depends(verify_csrf)]
)
async def update_client(
    client_id: uuid.UUID,
    payload: ClientUpdateRequest,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> ClientDetailResponse:
    try:
        client = await client_service.update_client(db, client_id, payload)
    except client_service.ClientNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=_NOT_FOUND_DETAIL
        ) from None
    return _detail_response(client)


@router.post(
    "/{client_id}/deactivate",
    response_model=ClientDetailResponse,
    dependencies=[Depends(verify_csrf)],
)
async def deactivate_client(
    client_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> ClientDetailResponse:
    try:
        client = await client_service.deactivate_client(db, client_id)
    except client_service.ClientNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=_NOT_FOUND_DETAIL
        ) from None
    return _detail_response(client)


@router.post(
    "/{client_id}/activate",
    response_model=ClientDetailResponse,
    dependencies=[Depends(verify_csrf)],
)
async def activate_client(
    client_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> ClientDetailResponse:
    try:
        client = await client_service.activate_client(db, client_id)
    except client_service.ClientNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=_NOT_FOUND_DETAIL
        ) from None
    return _detail_response(client)


@router.put(
    "/{client_id}/anamnesis",
    response_model=AnamnesisResponse,
    dependencies=[Depends(verify_csrf)],
)
async def upsert_client_anamnesis(
    client_id: uuid.UUID,
    payload: AnamnesisRequest,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> AnamnesisResponse:
    try:
        anamnesis = await client_service.upsert_anamnesis(db, client_id, payload)
    except client_service.ClientNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=_NOT_FOUND_DETAIL
        ) from None
    return _anamnesis_response(anamnesis)


@router.put(
    "/{client_id}/consent",
    response_model=ConsentResponse,
    dependencies=[Depends(verify_csrf)],
)
async def upsert_client_consent(
    client_id: uuid.UUID,
    payload: ConsentRequest,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> ConsentResponse:
    try:
        consent = await client_service.upsert_consent(db, client_id, payload)
    except client_service.ClientNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=_NOT_FOUND_DETAIL
        ) from None
    return _consent_response(consent)
