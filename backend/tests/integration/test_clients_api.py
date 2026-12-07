"""Testes de integracao dos endpoints de clientes. Cobrem os Acceptance
Scenarios de spec.md (US1-US6) e os edge cases documentados em quickstart.md.
"""

import pytest
from httpx import AsyncClient

from src.models.user import User

VALID_PASSWORD = "Senha-Forte-123"


async def _login(client: AsyncClient, user: User) -> None:
    response = await client.post(
        "/api/auth/login", json={"email": user.email, "password": VALID_PASSWORD}
    )
    assert response.status_code == 200


# --- US1: Cadastro de novo cliente ------------------------------------------


@pytest.mark.asyncio
async def test_create_client_with_only_full_name_returns_201(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)

    response = await client.post("/api/clients", json={"full_name": "Ana Souza"})

    assert response.status_code == 201
    body = response.json()
    assert body["full_name"] == "Ana Souza"
    assert body["is_active"] is True
    assert body["created_at"] is not None


@pytest.mark.asyncio
async def test_create_client_without_full_name_returns_422(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)

    response = await client.post("/api/clients", json={"email": "not-an-email"})

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_client_with_malformed_email_returns_422(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)

    response = await client.post(
        "/api/clients", json={"full_name": "Ana Souza", "email": "nao-e-email"}
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_client_without_session_returns_401(client: AsyncClient) -> None:
    response = await client.post("/api/clients", json={"full_name": "Ana Souza"})

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_client_with_matching_name_returns_409_without_creating(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    await client.post("/api/clients", json={"full_name": "Ana Souza"})

    response = await client.post("/api/clients", json={"full_name": "ana souza"})

    assert response.status_code == 409
    body = response.json()
    assert len(body["possible_duplicates"]) == 1

    listing = await client.get("/api/clients")
    assert listing.json()["total"] == 1


@pytest.mark.asyncio
async def test_create_client_with_confirm_duplicate_creates_independent_record(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    await client.post("/api/clients", json={"full_name": "Ana Souza"})

    response = await client.post(
        "/api/clients", json={"full_name": "Ana Souza", "confirm_duplicate": True}
    )

    assert response.status_code == 201
    listing = await client.get("/api/clients")
    assert listing.json()["total"] == 2


# --- US2: Listagem e pesquisa de clientes ativos ----------------------------


@pytest.mark.asyncio
async def test_list_clients_returns_expected_fields(client: AsyncClient, test_user: User) -> None:
    await _login(client, test_user)
    await client.post(
        "/api/clients",
        json={"full_name": "Bruno Lima", "phone": "11999990000", "email": "bruno@example.com"},
    )

    response = await client.get("/api/clients")

    assert response.status_code == 200
    item = response.json()["items"][0]
    for field in ("id", "full_name", "phone", "whatsapp", "email", "created_at", "is_active"):
        assert field in item


@pytest.mark.asyncio
async def test_deactivated_client_does_not_appear_in_default_listing(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Carla Dias"})
    client_id = created.json()["id"]

    await client.post(f"/api/clients/{client_id}/deactivate")
    response = await client.get("/api/clients")

    assert all(item["id"] != client_id for item in response.json()["items"])


@pytest.mark.asyncio
async def test_search_is_partial_and_case_insensitive(client: AsyncClient, test_user: User) -> None:
    await _login(client, test_user)
    await client.post("/api/clients", json={"full_name": "Daniela Alves"})

    response = await client.get("/api/clients", params={"q": "aniela alv"})

    names = [item["full_name"] for item in response.json()["items"]]
    assert "Daniela Alves" in names


@pytest.mark.asyncio
async def test_search_without_match_returns_empty_list(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    await client.post("/api/clients", json={"full_name": "Eduardo Melo"})

    response = await client.get("/api/clients", params={"q": "nome-inexistente-xyz"})

    assert response.json()["items"] == []


@pytest.mark.asyncio
async def test_empty_search_returns_default_active_listing(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    await client.post("/api/clients", json={"full_name": "Fabio Nunes"})

    response = await client.get("/api/clients", params={"q": ""})

    assert response.json()["total"] >= 1


# --- US3: Visualizacao da ficha completa ------------------------------------


@pytest.mark.asyncio
async def test_get_client_ficha_has_null_anamnesis_and_consent_when_absent(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Gabriela Rocha"})
    client_id = created.json()["id"]

    response = await client.get(f"/api/clients/{client_id}")

    assert response.status_code == 200
    body = response.json()
    assert body["anamnesis"] is None
    assert body["consent"] is None


@pytest.mark.asyncio
async def test_get_deactivated_client_still_returns_full_data(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Helena Costa"})
    client_id = created.json()["id"]
    await client.post(f"/api/clients/{client_id}/deactivate")

    response = await client.get(f"/api/clients/{client_id}")

    assert response.status_code == 200
    assert response.json()["is_active"] is False


@pytest.mark.asyncio
async def test_get_nonexistent_client_returns_structured_404(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)

    response = await client.get("/api/clients/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404
    assert set(response.json().keys()) == {"detail"}


# --- US4: Anamnese, consentimento e observacoes -----------------------------


@pytest.mark.asyncio
async def test_upsert_anamnesis_with_partial_fields(client: AsyncClient, test_user: User) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Igor Pinto"})
    client_id = created.json()["id"]

    response = await client.put(f"/api/clients/{client_id}/anamnesis", json={"allergies": "Latex"})

    assert response.status_code == 200
    ficha = await client.get(f"/api/clients/{client_id}")
    anamnesis = ficha.json()["anamnesis"]
    assert anamnesis["allergies"] == "Latex"
    assert anamnesis["skin_notes"] is None


@pytest.mark.asyncio
async def test_upsert_consent_reflects_current_state(client: AsyncClient, test_user: User) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Julia Freitas"})
    client_id = created.json()["id"]

    response = await client.put(
        f"/api/clients/{client_id}/consent",
        json={"status": "aceito", "consented_at": "2026-09-25T10:00:00Z"},
    )

    assert response.status_code == 200
    ficha = await client.get(f"/api/clients/{client_id}")
    assert ficha.json()["consent"]["status"] == "aceito"


@pytest.mark.asyncio
async def test_repeated_upsert_keeps_only_latest_values(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Karla Vieira"})
    client_id = created.json()["id"]

    await client.put(f"/api/clients/{client_id}/anamnesis", json={"allergies": "Latex"})
    await client.put(f"/api/clients/{client_id}/anamnesis", json={"allergies": "Nenhuma"})
    await client.put(f"/api/clients/{client_id}/consent", json={"status": "pendente"})
    await client.put(f"/api/clients/{client_id}/consent", json={"status": "aceito"})

    ficha = await client.get(f"/api/clients/{client_id}")
    body = ficha.json()
    assert body["anamnesis"]["allergies"] == "Nenhuma"
    assert body["consent"]["status"] == "aceito"


@pytest.mark.asyncio
async def test_consent_with_invalid_status_returns_422(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Leandro Souza"})
    client_id = created.json()["id"]

    response = await client.put(f"/api/clients/{client_id}/consent", json={"status": "invalido"})

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_patch_client_updates_only_general_notes(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Marcia Teixeira"})
    client_id = created.json()["id"]

    response = await client.patch(
        f"/api/clients/{client_id}", json={"general_notes": "Prefere sessoes pela manha."}
    )

    assert response.status_code == 200
    assert response.json()["general_notes"] == "Prefere sessoes pela manha."


# --- US5: Edicao dos dados cadastrais ----------------------------------------


@pytest.mark.asyncio
async def test_patch_client_updates_phone_reflected_in_ficha_and_listing(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Nicolas Alves"})
    client_id = created.json()["id"]

    response = await client.patch(f"/api/clients/{client_id}", json={"phone": "11988887777"})
    assert response.status_code == 200

    ficha = await client.get(f"/api/clients/{client_id}")
    assert ficha.json()["phone"] == "11988887777"

    listing = await client.get("/api/clients")
    item = next(i for i in listing.json()["items"] if i["id"] == client_id)
    assert item["phone"] == "11988887777"


@pytest.mark.asyncio
async def test_patch_client_with_malformed_email_returns_422_and_keeps_previous_data(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post(
        "/api/clients", json={"full_name": "Otavio Barros", "phone": "11977776666"}
    )
    client_id = created.json()["id"]

    response = await client.patch(f"/api/clients/{client_id}", json={"email": "nao-e-email"})

    assert response.status_code == 422
    ficha = await client.get(f"/api/clients/{client_id}")
    assert ficha.json()["phone"] == "11977776666"


# --- US6: Desativacao e reativacao de cliente --------------------------------


@pytest.mark.asyncio
async def test_deactivate_active_client_only_changes_status(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post(
        "/api/clients", json={"full_name": "Patricia Gomes", "phone": "11966665555"}
    )
    client_id = created.json()["id"]

    response = await client.post(f"/api/clients/{client_id}/deactivate")

    assert response.status_code == 200
    body = response.json()
    assert body["is_active"] is False
    assert body["phone"] == "11966665555"


@pytest.mark.asyncio
async def test_deactivated_client_data_remains_intact_via_ficha(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post(
        "/api/clients", json={"full_name": "Quenia Ramos", "city": "Sao Paulo"}
    )
    client_id = created.json()["id"]
    await client.post(f"/api/clients/{client_id}/deactivate")

    ficha = await client.get(f"/api/clients/{client_id}")

    assert ficha.json()["city"] == "Sao Paulo"


@pytest.mark.asyncio
async def test_activate_reverses_deactivation_without_changing_data(
    client: AsyncClient, test_user: User
) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Rafael Souza"})
    client_id = created.json()["id"]
    await client.post(f"/api/clients/{client_id}/deactivate")

    response = await client.post(f"/api/clients/{client_id}/activate")

    assert response.status_code == 200
    assert response.json()["is_active"] is True
    listing = await client.get("/api/clients")
    assert any(item["id"] == client_id for item in listing.json()["items"])


@pytest.mark.asyncio
async def test_deactivate_and_activate_are_idempotent(client: AsyncClient, test_user: User) -> None:
    await _login(client, test_user)
    created = await client.post("/api/clients", json={"full_name": "Sandra Lopes"})
    client_id = created.json()["id"]

    first = await client.post(f"/api/clients/{client_id}/deactivate")
    second = await client.post(f"/api/clients/{client_id}/deactivate")
    assert first.status_code == 200
    assert second.status_code == 200

    await client.post(f"/api/clients/{client_id}/activate")
    third = await client.post(f"/api/clients/{client_id}/activate")
    assert third.status_code == 200
