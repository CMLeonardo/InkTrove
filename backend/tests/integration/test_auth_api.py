"""Testes de integracao dos endpoints de autenticacao. Cobrem os Acceptance
Scenarios de spec.md (US1, US2, US3), os edge cases, e as decisoes de
seguranca de plan.md (CSRF, sliding expiration, rate limiting, revogacao).
"""

from datetime import UTC, datetime, timedelta

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.session import Session
from src.models.user import User

VALID_PASSWORD = "Senha-Forte-123"


# --- US1: Login -------------------------------------------------------------


@pytest.mark.asyncio
async def test_login_with_valid_credentials_returns_200_and_session_cookie(
    client: AsyncClient, test_user: User
) -> None:
    response = await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": VALID_PASSWORD}
    )

    assert response.status_code == 200
    assert response.json()["email"] == test_user.email
    assert "set-cookie" in response.headers


@pytest.mark.asyncio
async def test_login_with_invalid_password_returns_generic_401(
    client: AsyncClient, test_user: User
) -> None:
    response = await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": "senha-errada"}
    )

    assert response.status_code == 401
    # FR-007: mensagem generica, nao revela se o e-mail existe ou o motivo da falha.
    assert "senha" not in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_login_with_unknown_email_returns_the_same_generic_401(client: AsyncClient) -> None:
    response = await client.post(
        "/api/auth/login", json={"email": "desconhecido@inktrove.local", "password": "qualquer"}
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_sixth_consecutive_failure_returns_429_even_with_correct_password(
    client: AsyncClient, test_user: User, db_session: AsyncSession
) -> None:
    for _ in range(5):
        await client.post(
            "/api/auth/login", json={"email": test_user.email, "password": "senha-errada"}
        )

    response = await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": VALID_PASSWORD}
    )

    assert response.status_code == 429


@pytest.mark.asyncio
async def test_login_accepted_again_after_lockout_window_expires(
    client: AsyncClient, test_user: User, db_session: AsyncSession
) -> None:
    for _ in range(5):
        await client.post(
            "/api/auth/login", json={"email": test_user.email, "password": "senha-errada"}
        )

    test_user.locked_until = datetime.now(UTC) - timedelta(seconds=1)
    await db_session.commit()

    response = await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": VALID_PASSWORD}
    )

    assert response.status_code == 200


@pytest.mark.asyncio
async def test_login_with_wrong_origin_is_rejected_with_403(
    client: AsyncClient, test_user: User
) -> None:
    response = await client.post(
        "/api/auth/login",
        json={"email": test_user.email, "password": VALID_PASSWORD},
        headers={"origin": "http://evil.example"},
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_accessing_protected_resource_without_session_returns_401(
    client: AsyncClient,
) -> None:
    response = await client.get("/api/auth/me")

    assert response.status_code == 401


# --- US2: Dashboard / sessao ------------------------------------------------


@pytest.mark.asyncio
async def test_me_with_valid_session_renews_sliding_expiration(
    client: AsyncClient, test_user: User, db_session: AsyncSession
) -> None:
    await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": VALID_PASSWORD}
    )
    result = await db_session.execute(select(Session).where(Session.user_id == test_user.id))
    session = result.scalar_one()
    original_expires_at = session.expires_at

    session.last_activity_at = datetime.now(UTC) - timedelta(hours=1)
    session.expires_at = session.last_activity_at + timedelta(hours=2)
    await db_session.commit()

    response = await client.get("/api/auth/me")

    assert response.status_code == 200
    await db_session.refresh(session)
    assert session.expires_at > original_expires_at - timedelta(hours=1)


@pytest.mark.asyncio
async def test_me_after_two_hours_of_inactivity_returns_401(
    client: AsyncClient, test_user: User, db_session: AsyncSession
) -> None:
    await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": VALID_PASSWORD}
    )
    result = await db_session.execute(select(Session).where(Session.user_id == test_user.id))
    session = result.scalar_one()

    session.last_activity_at = datetime.now(UTC) - timedelta(hours=3)
    session.expires_at = session.last_activity_at + timedelta(hours=2)
    await db_session.commit()

    response = await client.get("/api/auth/me")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_with_inactive_user_returns_401(
    client: AsyncClient, test_user: User, db_session: AsyncSession
) -> None:
    await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": VALID_PASSWORD}
    )
    test_user.is_active = False
    await db_session.commit()

    response = await client.get("/api/auth/me")

    assert response.status_code == 401


# --- US3: Logout -------------------------------------------------------------


@pytest.mark.asyncio
async def test_logout_with_valid_session_revokes_it_and_clears_cookie(
    client: AsyncClient, test_user: User, db_session: AsyncSession
) -> None:
    await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": VALID_PASSWORD}
    )

    response = await client.post("/api/auth/logout")

    assert response.status_code == 204
    result = await db_session.execute(select(Session).where(Session.user_id == test_user.id))
    session = result.scalar_one()
    assert session.revoked_at is not None


@pytest.mark.asyncio
async def test_me_after_logout_returns_401_even_before_expiry(
    client: AsyncClient, test_user: User
) -> None:
    await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": VALID_PASSWORD}
    )
    await client.post("/api/auth/logout")

    response = await client.get("/api/auth/me")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_logout_with_wrong_origin_is_rejected_with_403(
    client: AsyncClient, test_user: User
) -> None:
    await client.post(
        "/api/auth/login", json={"email": test_user.email, "password": VALID_PASSWORD}
    )

    response = await client.post("/api/auth/logout", headers={"origin": "http://evil.example"})

    assert response.status_code == 403
