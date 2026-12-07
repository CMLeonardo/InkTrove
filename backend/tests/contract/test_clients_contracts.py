"""Testes de contrato contra contracts/clients-api.yaml: validam apenas o
formato (campos, tipos, codigos HTTP) das respostas - nao o comportamento de
negocio (coberto pelos testes de integracao em tests/integration/test_clients_api.py).
"""

import pytest
from httpx import AsyncClient

from src.models.user import User

VALID_PASSWORD = "Senha-Forte-123"

CLIENT_DETAIL_FIELDS = {
    "id",
    "full_name",
    "social_name",
    "birth_date",
    "phone",
    "whatsapp",
    "email",
    "address",
    "city",
    "state",
    "general_notes",
    "is_active",
    "created_at",
    "updated_at",
    "anamnesis",
    "consent",
}
CLIENT_LIST_ITEM_FIELDS = {
    "id",
    "full_name",
    "phone",
    "whatsapp",
    "email",
    "is_active",
    "created_at",
}
CLIENT_LIST_PAGE_FIELDS = {"items", "total", "page", "page_size"}
ERROR_RESPONSE_FIELDS = {"detail"}
DUPLICATE_WARNING_FIELDS = {"detail", "possible_duplicates"}
ANAMNESIS_RESPONSE_FIELDS = {
    "allergies",
    "skin_notes",
    "healing_notes",
    "medications",
    "other_notes",
    "updated_at",
}
CONSENT_RESPONSE_FIELDS = {"status", "consented_at", "term_version", "note", "updated_at"}
ORM_INTERNAL_FIELDS = {"password_hash", "token", "token_hash"}


async def _login(client: AsyncClient, user: User) -> None:
    response = await client.post(
        "/api/auth/login", json={"email": user.email, "password": VALID_PASSWORD}
    )
    assert response.status_code == 200


# --- POST /clients -----------------------------------------------------------


@pytest.mark.asyncio
async def test_create_client_success_matches_client_detail_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)

    response = await client.post("/api/clients", json={"full_name": "Ana Souza"})

    assert response.status_code == 201
    body = response.json()
    assert set(body.keys()) == CLIENT_DETAIL_FIELDS
    assert not ORM_INTERNAL_FIELDS & set(body.keys())


@pytest.mark.asyncio
async def test_create_client_without_session_matches_error_schema(client: AsyncClient) -> None:
    response = await client.post("/api/clients", json={"full_name": "Ana Souza"})

    assert response.status_code == 401
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS


@pytest.mark.asyncio
async def test_create_client_validation_error_matches_error_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)

    response = await client.post("/api/clients", json={"full_name": ""})

    assert response.status_code == 422
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS


@pytest.mark.asyncio
async def test_create_client_duplicate_matches_duplicate_warning_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    await client.post("/api/clients", json={"full_name": "Ana Souza"})

    response = await client.post("/api/clients", json={"full_name": "Ana Souza"})

    assert response.status_code == 409
    body = response.json()
    assert set(body.keys()) == DUPLICATE_WARNING_FIELDS
    assert set(body["possible_duplicates"][0].keys()) == CLIENT_LIST_ITEM_FIELDS


# --- GET /clients --------------------------------------------------------------


@pytest.mark.asyncio
async def test_list_clients_matches_client_list_page_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    await client.post("/api/clients", json={"full_name": "Bruno Lima"})

    response = await client.get("/api/clients")

    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == CLIENT_LIST_PAGE_FIELDS
    assert set(body["items"][0].keys()) == CLIENT_LIST_ITEM_FIELDS


@pytest.mark.asyncio
async def test_list_clients_without_session_matches_error_schema(client: AsyncClient) -> None:
    response = await client.get("/api/clients")

    assert response.status_code == 401
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS


# --- GET /clients/{clientId} ---------------------------------------------------


@pytest.mark.asyncio
async def test_get_client_matches_client_detail_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Carla Dias"})

    response = await client.get(f"/api/clients/{created.json()['id']}")

    assert response.status_code == 200
    assert set(response.json().keys()) == CLIENT_DETAIL_FIELDS


@pytest.mark.asyncio
async def test_get_nonexistent_client_matches_error_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)

    response = await client.get("/api/clients/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS


# --- PATCH /clients/{clientId} --------------------------------------------------


@pytest.mark.asyncio
async def test_patch_client_success_matches_client_detail_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Daniela Alves"})

    response = await client.patch(
        f"/api/clients/{created.json()['id']}", json={"phone": "11999998888"}
    )

    assert response.status_code == 200
    assert set(response.json().keys()) == CLIENT_DETAIL_FIELDS


@pytest.mark.asyncio
async def test_patch_client_wrong_origin_returns_403(client: AsyncClient, test_user: User) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Daniela Alves"})

    response = await client.patch(
        f"/api/clients/{created.json()['id']}",
        json={"phone": "11999998888"},
        headers={"origin": "http://evil.example"},
    )

    assert response.status_code == 403
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS


@pytest.mark.asyncio
async def test_patch_nonexistent_client_matches_error_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)

    response = await client.patch(
        "/api/clients/00000000-0000-0000-0000-000000000000", json={"phone": "11999998888"}
    )

    assert response.status_code == 404
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS


# --- PUT /clients/{clientId}/anamnesis e /consent -------------------------------


@pytest.mark.asyncio
async def test_upsert_anamnesis_matches_anamnesis_response_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Eduardo Melo"})

    response = await client.put(
        f"/api/clients/{created.json()['id']}/anamnesis", json={"allergies": "Latex"}
    )

    assert response.status_code == 200
    assert set(response.json().keys()) == ANAMNESIS_RESPONSE_FIELDS


@pytest.mark.asyncio
async def test_upsert_consent_matches_consent_response_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Fabio Nunes"})

    response = await client.put(
        f"/api/clients/{created.json()['id']}/consent", json={"status": "pendente"}
    )

    assert response.status_code == 200
    assert set(response.json().keys()) == CONSENT_RESPONSE_FIELDS


@pytest.mark.asyncio
async def test_upsert_consent_invalid_status_matches_error_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Gabriela Rocha"})

    response = await client.put(
        f"/api/clients/{created.json()['id']}/consent", json={"status": "invalido"}
    )

    assert response.status_code == 422
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS


@pytest.mark.asyncio
async def test_upsert_anamnesis_nonexistent_client_matches_error_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)

    response = await client.put(
        "/api/clients/00000000-0000-0000-0000-000000000000/anamnesis",
        json={"allergies": "Latex"},
    )

    assert response.status_code == 404
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS


# --- POST /clients/{clientId}/deactivate e /activate ----------------------------


@pytest.mark.asyncio
async def test_deactivate_client_matches_client_detail_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Helena Costa"})

    response = await client.post(f"/api/clients/{created.json()['id']}/deactivate")

    assert response.status_code == 200
    assert set(response.json().keys()) == CLIENT_DETAIL_FIELDS


@pytest.mark.asyncio
async def test_activate_client_matches_client_detail_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Igor Pinto"})
    client_id = created.json()["id"]
    await client.post(f"/api/clients/{client_id}/deactivate")

    response = await client.post(f"/api/clients/{client_id}/activate")

    assert response.status_code == 200
    assert set(response.json().keys()) == CLIENT_DETAIL_FIELDS


@pytest.mark.asyncio
async def test_deactivate_nonexistent_client_matches_error_schema(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)

    response = await client.post("/api/clients/00000000-0000-0000-0000-000000000000/deactivate")

    assert response.status_code == 404
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS


@pytest.mark.asyncio
async def test_deactivate_without_session_matches_error_schema(client: AsyncClient) -> None:
    response = await client.post("/api/clients/00000000-0000-0000-0000-000000000000/deactivate")

    assert response.status_code == 401
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS
