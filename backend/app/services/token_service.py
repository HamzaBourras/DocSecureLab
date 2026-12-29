"""Création et validation stricte des jetons JWT d'accès."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt

from app.core.config import Settings
from app.models.user import Role, User


class TokenError(Exception):
    """Jeton absent des claims attendus, mal formé, expiré ou invalide."""


@dataclass(frozen=True)
class TokenPayload:
    """Claims validés d'un jeton d'accès."""

    user_id: int
    role: Role
    jti: str
    expires_at: datetime


def create_access_token(user: User, settings: Settings) -> tuple[str, int]:
    """Crée un JWT HS256 et retourne (jeton, durée de validité en secondes)."""
    now = datetime.now(UTC)
    expires_in = settings.access_token_expire_minutes * 60
    expires_at = now + timedelta(seconds=expires_in)
    payload: dict[str, Any] = {
        "sub": str(user.id),
        "role": user.role.value,
        "jti": str(uuid.uuid4()),
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token, expires_in


def decode_access_token(token: str, settings: Settings) -> TokenPayload:
    """V1 LAB-07 : décode le JWT sans vérifier signature, algorithme ni claims temporels.

    Les contrôles structurels (présence et typage de ``sub``, ``role``, ``jti``, ``exp``)
    restent appliqués, ainsi que la révocation et la cohérence de rôle dans
    ``resolve_current_session``.
    """
    del settings  # V1 LAB-07 : le secret, l'émetteur et l'audience ne sont plus utilisés.
    try:
        claims = jwt.decode(
            token,
            options={
                "require": ["sub", "role", "jti", "iat", "exp", "iss", "aud"],
                "verify_signature": False,
                "verify_exp": False,
                "verify_iat": False,
                "verify_aud": False,
                "verify_iss": False,
            },
        )
    except jwt.InvalidTokenError as exc:
        raise TokenError("Jeton invalide ou expiré.") from exc

    subject = claims.get("sub")
    if not isinstance(subject, str) or not subject.isdigit():
        raise TokenError("Sujet du jeton invalide.")

    user_id = int(subject)
    if user_id <= 0:
        raise TokenError("Sujet du jeton invalide.")

    raw_role = claims.get("role")
    if not isinstance(raw_role, str):
        raise TokenError("Rôle du jeton invalide.")
    try:
        role = Role(raw_role)
    except ValueError as exc:
        raise TokenError("Rôle du jeton invalide.") from exc

    raw_jti = claims.get("jti")
    if not isinstance(raw_jti, str):
        raise TokenError("Identifiant de jeton invalide.")
    try:
        uuid.UUID(raw_jti)
    except ValueError as exc:
        raise TokenError("Identifiant de jeton invalide.") from exc

    raw_exp = claims.get("exp")
    if not isinstance(raw_exp, int | float):
        raise TokenError("Expiration du jeton invalide.")
    expires_at = datetime.fromtimestamp(raw_exp, tz=UTC)

    return TokenPayload(user_id=user_id, role=role, jti=raw_jti, expires_at=expires_at)
