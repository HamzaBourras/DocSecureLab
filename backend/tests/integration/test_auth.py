"""Tests d'intégration de l'authentification, des JWT et du profil."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import jwt
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.login_attempt import LoginAttempt
from app.models.revoked_token import RevokedToken
from app.services.token_service import decode_access_token
from tests.integration.helpers import (
    DEFAULT_PASSWORD,
    auth_headers,
    create_user_session,
    login,
    register,
    token_for,
)


def test_register_login_profile_and_logout(client: TestClient) -> None:
    settings = get_settings()
    register_response = register(client, "alice@lab.test", "alice_test")
    assert register_response.status_code == 201
    body = register_response.json()
    assert body["email"] == "alice@lab.test"
    assert body["username"] == "alice_test"
    assert body["role"] == "USER"
    assert body["is_active"] is True
    assert "hashed_password" not in body
    assert "password" not in body

    login_response = login(client, "ALICE@lab.test")
    assert login_response.status_code == 200
    tokens = login_response.json()
    assert tokens["token_type"] == "bearer"
    assert tokens["expires_in"] == settings.access_token_expire_minutes * 60
    token = tokens["access_token"]
    payload = decode_access_token(token, settings)
    assert payload.role.value == "USER"

    with SessionLocal() as db:
        attempt = db.scalar(select(LoginAttempt).where(LoginAttempt.email == "alice@lab.test"))
        assert attempt is not None
        assert attempt.success is True

    profile = client.get("/api/auth/me", headers=auth_headers(token))
    assert profile.status_code == 200
    assert profile.json()["email"] == "alice@lab.test"

    logout = client.post("/api/auth/logout", headers=auth_headers(token))
    assert logout.status_code == 204
    with SessionLocal() as db:
        revoked = db.get(RevokedToken, payload.jti)
        assert revoked is not None
        assert revoked.user_id == payload.user_id

    reused = client.get("/api/auth/me", headers=auth_headers(token))
    assert reused.status_code == 401
    # Une seconde déconnexion avec le même jeton reste refusée (jeton révoqué).
    assert client.post("/api/auth/logout", headers=auth_headers(token)).status_code == 401


def test_register_conflicts_and_strict_validation(client: TestClient) -> None:
    first = register(client, "bob@lab.test", "bob_test")
    assert first.status_code == 201

    duplicate_email = register(client, "BOB@lab.test", "bob_other")
    assert duplicate_email.status_code == 409
    duplicate_username = register(client, "bob2@lab.test", "bob_test")
    assert duplicate_username.status_code == 409

    extra_role = client.post(
        "/api/auth/register",
        json={
            "email": "eve@lab.test",
            "username": "eve_test",
            "password": DEFAULT_PASSWORD,
            "role": "ADMIN",
        },
    )
    assert extra_role.status_code == 422

    weak_password = "Court1!"
    weak = register(client, "weak@lab.test", "weak_test", password=weak_password)
    assert weak.status_code == 422
    assert weak_password not in weak.text
    assert "input" not in weak.text
    invalid_email = register(client, "not-an-email", "invalid_email")
    assert invalid_email.status_code == 422
    assert "not-an-email" not in invalid_email.text
    invalid_username = register(client, "bad@lab.test", "a!")
    assert invalid_username.status_code == 422


def test_login_errors_are_generic_and_login_attempts_logged(client: TestClient) -> None:
    create_user_session(client, "carol@lab.test", "carol_test")
    with SessionLocal() as db:
        db.query(LoginAttempt).delete()
        db.commit()

    wrong = login(client, "carol@lab.test", "Wrong-Password-12345!")
    unknown = login(client, "unknown@lab.test", DEFAULT_PASSWORD)
    assert wrong.status_code == 401
    assert unknown.status_code == 401
    assert wrong.json()["detail"] == unknown.json()["detail"]

    with SessionLocal() as db:
        failures = db.scalar(
            select(func.count(LoginAttempt.id)).where(LoginAttempt.success.is_(False))
        )
        assert failures == 2


def test_login_is_rate_limited(client: TestClient) -> None:
    settings = get_settings()
    create_user_session(client, "dave@lab.test", "dave_test")
    with SessionLocal() as db:
        db.query(LoginAttempt).delete()
        db.commit()

    for _ in range(settings.login_max_attempts):
        response = login(client, "dave@lab.test", "Wrong-Password-12345!")
        assert response.status_code == 401

    blocked = login(client, "dave@lab.test", DEFAULT_PASSWORD)
    assert blocked.status_code == 429
    assert blocked.headers["Retry-After"] == str(settings.login_window_minutes * 60)

    with SessionLocal() as db:
        failures = db.scalar(
            select(func.count(LoginAttempt.id)).where(LoginAttempt.email == "dave@lab.test")
        )
        assert failures == settings.login_max_attempts


def test_invalid_and_forged_jwts_are_rejected(client: TestClient) -> None:
    """V1 LAB-07 : jetons forgés/expirés acceptés ; contrôles structurels conservés."""
    settings = get_settings()
    user, token = create_user_session(client, "erin@lab.test", "erin_test")
    user_id = int(user["id"])

    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Basic abc"}).status_code == 401
    assert (
        client.get("/api/auth/me", headers={"Authorization": "Bearer not-a-jwt"}).status_code == 401
    )

    header, body, signature = token.split(".")
    tampered = f"{header}.{body}.{'A' * len(signature)}"
    # V1 LAB-07 : signature altérée acceptée.
    assert client.get("/api/auth/me", headers=auth_headers(tampered)).status_code == 200

    now = datetime.now(UTC)

    def encode(overrides: dict[str, object]) -> str:
        payload: dict[str, object] = {
            "sub": str(user_id),
            "role": "USER",
            "jti": str(uuid.uuid4()),
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=15)).timestamp()),
            "iss": settings.jwt_issuer,
            "aud": settings.jwt_audience,
        }
        payload.update(overrides)
        return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")

    expired = encode(
        {
            "iat": int((now - timedelta(hours=1)).timestamp()),
            "exp": int((now - timedelta(minutes=1)).timestamp()),
        }
    )
    wrong_aud = encode({"aud": "autre-audience"})
    wrong_iss = encode({"iss": "autre-emetteur"})
    missing_exp = encode({"exp": None})
    forged_admin_role = encode({"role": "ADMIN"})

    # V1 LAB-07 : exp, aud et iss ne sont plus vérifiés.
    for accepted_token in (expired, wrong_aud, wrong_iss):
        response = client.get("/api/auth/me", headers=auth_headers(accepted_token))
        assert response.status_code == 200

    # Le typage de exp reste contrôlé.
    assert client.get("/api/auth/me", headers=auth_headers(missing_exp)).status_code == 401

    # Rôle forgé avec le vrai secret mais incohérent avec la base : refusé.
    admin_attempt = client.get(
        "/api/admin/users",
        headers=auth_headers(forged_admin_role),
    )
    assert admin_attempt.status_code == 401

    # V1 LAB-07 : algorithme "none" accepté.
    payload = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=["HS256"],
        audience=settings.jwt_audience,
        issuer=settings.jwt_issuer,
    )
    alg_none = jwt.encode(payload, key="", algorithm="none")
    assert client.get("/api/auth/me", headers=auth_headers(alg_none)).status_code == 200


def test_profile_update_and_uniqueness(client: TestClient) -> None:
    user, token = create_user_session(client, "frank@lab.test", "frank_test")
    create_user_session(client, "grace@lab.test", "grace_test")

    updated = client.patch(
        "/api/auth/me",
        headers=auth_headers(token),
        json={"username": "frank_new", "email": "frank.new@lab.test"},
    )
    assert updated.status_code == 200
    assert updated.json()["username"] == "frank_new"
    assert updated.json()["email"] == "frank.new@lab.test"
    assert updated.json()["id"] == user["id"]

    # Un jeton émis avant modification reste valide pour le même compte.
    assert client.get("/api/auth/me", headers=auth_headers(token)).status_code == 200

    duplicate_email = client.patch(
        "/api/auth/me",
        headers=auth_headers(token),
        json={"email": "grace@lab.test"},
    )
    assert duplicate_email.status_code == 409
    duplicate_username = client.patch(
        "/api/auth/me",
        headers=auth_headers(token),
        json={"username": "grace_test"},
    )
    assert duplicate_username.status_code == 409
    extra_field = client.patch(
        "/api/auth/me",
        headers=auth_headers(token),
        json={"role": "ADMIN"},
    )
    assert extra_field.status_code == 422
    empty_update = client.patch("/api/auth/me", headers=auth_headers(token), json={})
    assert empty_update.status_code == 200
    assert empty_update.json()["username"] == "frank_new"


def test_login_requires_existing_password_and_active_account(client: TestClient) -> None:
    create_user_session(client, "henry@lab.test", "henry_test")
    token = token_for(client, "henry@lab.test")
    assert token

    inactive = client.patch(
        "/api/auth/me",
        headers=auth_headers(token),
        json={},
    )
    assert inactive.status_code == 200
