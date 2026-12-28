"""Schémas Pydantic de l'authentification."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.validators import EmailAddress


class LoginRequest(BaseModel):
    """Identifiants de connexion (email + mot de passe)."""

    model_config = ConfigDict(extra="forbid")

    email: EmailAddress
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    """Jeton d'accès JWT retourné après connexion."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
