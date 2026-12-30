"""Tests unitaires : Argon2id, JWT, validation Pydantic."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.security import hash_password, verify_password
from app.models.user import Role, User
from app.schemas.auth import LoginRequest
from app.schemas.user import ProfileUpdateRequest, RegisterRequest
from app.services.token_service import (
    TokenError,
    create_access_token,
    decode_access_token,
)


def make_settings() -> Settings:
    return Settings(
        database_url="postgresql+psycopg://test:test@localhost:5432/docsecure_test",
        jwt_secret="unit-test-secret-0123456789abcdef0123456789",
        environment="test",
    )


def valid_payload(settings: Settings) -> dict[str, object]:
    now = datetime.now(UTC)
    return {
        "sub": "42",
        "role": "USER",
        "jti": str(uuid.uuid4()),
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=15)).timestamp()),
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
    }


def test_password_hash_is_argon2id_and_verifies() -> None:
    hashed = hash_password("Correct-Horse-12345!")
    assert hashed.startswith("$argon2id$")
    assert "Correct-Horse" not in hashed
    assert verify_password("Correct-Horse-12345!", hashed) is True
    assert verify_password("Wrong-Password-12345!", hashed) is False
    assert verify_password("anything", "not-a-valid-hash") is False


def test_create_and_decode_access_token() -> None:
    settings = make_settings()
    user = User(id=42, role=Role.USER)
    token, expires_in = create_access_token(user, settings)
    payload = decode_access_token(token, settings)
    assert expires_in == 900
    assert payload.user_id == 42
    assert payload.role == Role.USER
    assert uuid.UUID(payload.jti)
    assert payload.expires_at > datetime.now(UTC)


def test_decode_rejects_tampered_signature() -> None:
    """V2 : une signature modifiée est rejetée."""
    settings = make_settings()
    token, _ = create_access_token(User(id=1, role=Role.USER), settings)
    header, body, signature = token.split(".")
    tampered = f"{header}.{body}.{'A' * len(signature)}"
    with pytest.raises(TokenError):
        decode_access_token(tampered, settings)


def test_decode_rejects_alg_none_and_other_algorithm() -> None:
    """V2 : seuls l'algorithme configuré et sa signature sont acceptés."""
    settings = make_settings()
    payload = valid_payload(settings)
    none_token = jwt.encode(payload, key="", algorithm="none")
    with pytest.raises(TokenError):
        decode_access_token(none_token, settings)

    other_alg_token = jwt.encode(payload, settings.jwt_secret, algorithm="HS512")
    with pytest.raises(TokenError):
        decode_access_token(other_alg_token, settings)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("role", "SUPERADMIN"),
        ("sub", "not-a-number"),
        ("jti", "not-a-uuid"),
    ],
)
def test_decode_rejects_invalid_claims(field: str, value: str) -> None:
    """Les contrôles structurels des claims restent actifs en V1."""
    settings = make_settings()
    payload = valid_payload(settings)
    payload[field] = value
    token = jwt.encode(payload, settings.jwt_secret, algorithm="HS256")
    with pytest.raises(TokenError):
        decode_access_token(token, settings)


def test_decode_rejects_wrong_audience_issuer_and_expiration() -> None:
    """V2 : audience, émetteur et expiration sont vérifiés."""
    settings = make_settings()
    payload = valid_payload(settings)
    payload["aud"] = "autre-audience"
    payload["iss"] = "autre-emetteur"
    token = jwt.encode(payload, settings.jwt_secret, algorithm="HS256")
    with pytest.raises(TokenError):
        decode_access_token(token, settings)

    now = datetime.now(UTC)
    expired = valid_payload(settings)
    expired["iat"] = int((now - timedelta(hours=1)).timestamp())
    expired["exp"] = int((now - timedelta(minutes=1)).timestamp())
    expired_token = jwt.encode(expired, settings.jwt_secret, algorithm="HS256")
    with pytest.raises(TokenError):
        decode_access_token(expired_token, settings)


def test_decode_rejects_missing_claims() -> None:
    settings = make_settings()
    missing = valid_payload(settings)
    del missing["jti"]
    missing_token = jwt.encode(missing, settings.jwt_secret, algorithm="HS256")
    with pytest.raises(TokenError):
        decode_access_token(missing_token, settings)


def test_register_schema_forbids_extra_fields_and_weak_passwords() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="user@lab.test",
            username="valid_user",
            password="short",
        )
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="user@lab.test",
            username="valid_user",
            password="Long-Enough-Password-123!",
            role="ADMIN",
        )
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="not-an-email",
            username="valid_user",
            password="Long-Enough-Password-123!",
        )


def test_schemas_normalize_email_and_username() -> None:
    register = RegisterRequest(
        email="  User.Test@Lab.TEST ",
        username="  valid_user  ",
        password="Long-Enough-Password-123!",
    )
    assert register.email == "user.test@lab.test"
    assert register.username == "valid_user"

    login = LoginRequest(email=" USER.TEST@LAB.TEST ", password="x")
    assert login.email == "user.test@lab.test"

    profile = ProfileUpdateRequest(email=" NEW@LAB.TEST ", username=" new_name ")
    assert profile.email == "new@lab.test"
    assert profile.username == "new_name"
