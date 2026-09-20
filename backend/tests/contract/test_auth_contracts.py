"""Testes de contrato contra contracts/auth-api.yaml: validam apenas o
formato (campos, tipos, codigos HTTP) das respostas - nao o comportamento de
negocio (coberto pelos testes de integracao em tests/integration/test_auth_api.py).
"""

import pytest
from httpx import AsyncClient

from src.models.user import User

USER_RESPONSE_FIELDS = {"id", "email"}
ERROR_RESPONSE_FIELDS = {"detail"}
FORBIDDEN_FIELDS = {"password_hash", "token", "token_hash", "password"}


@pytest.mark.asyncio
async def test_login_success_matches_user_response_schema(
    client: AsyncClient, test_user: User
) -> None:
    response = await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": "Senha-Forte-123"}
    )

    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == USER_RESPONSE_FIELDS
    assert not FORBIDDEN_FIELDS & set(body.keys())
    assert "set-cookie" in response.headers


@pytest.mark.asyncio
async def test_login_failure_matches_error_response_schema(
    client: AsyncClient, test_user: User
) -> None:
    response = await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": "senha-errada"}
    )

    assert response.status_code == 401
    body = response.json()
    assert set(body.keys()) == ERROR_RESPONSE_FIELDS


@pytest.mark.asyncio
async def test_login_validation_error_matches_error_response_schema(client: AsyncClient) -> None:
    response = await client.post("/api/auth/login", json={"email": "nao-e-email", "password": "x"})

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_me_success_matches_user_response_schema(
    client: AsyncClient, test_user: User
) -> None:
    await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": "Senha-Forte-123"}
    )

    response = await client.get("/api/auth/me")

    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == USER_RESPONSE_FIELDS
    assert not FORBIDDEN_FIELDS & set(body.keys())


@pytest.mark.asyncio
async def test_me_without_session_matches_error_response_schema(client: AsyncClient) -> None:
    response = await client.get("/api/auth/me")

    assert response.status_code == 401
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS


@pytest.mark.asyncio
async def test_logout_success_returns_no_content(client: AsyncClient, test_user: User) -> None:
    await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": "Senha-Forte-123"}
    )

    response = await client.post("/api/auth/logout")

    assert response.status_code == 204
    assert response.content == b""


@pytest.mark.asyncio
async def test_logout_without_session_matches_error_response_schema(client: AsyncClient) -> None:
    response = await client.post("/api/auth/logout")

    assert response.status_code == 401
    assert set(response.json().keys()) == ERROR_RESPONSE_FIELDS
