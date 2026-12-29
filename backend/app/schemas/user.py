"""Schémas Pydantic liés aux utilisateurs."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.user import Role
from app.schemas.validators import EmailAddress

USERNAME_PATTERN = r"^[A-Za-z0-9_.-]+$"


def _strip_username(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip()
    return value


class UserRead(BaseModel):
    """Représentation publique d'un utilisateur, sans secret."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    role: Role
    is_active: bool
    created_at: datetime
    updated_at: datetime


class RegisterRequest(BaseModel):
    """Données d'inscription ; le rôle et l'état sont imposés par le serveur."""

    model_config = ConfigDict(extra="forbid")

    email: EmailAddress
    username: str = Field(min_length=3, max_length=50, pattern=USERNAME_PATTERN)
    password: str = Field(min_length=12, max_length=128)

    @field_validator("username", mode="before")
    @classmethod
    def strip_username(cls, value: Any) -> Any:
        return _strip_username(value)


class ProfileUpdateRequest(BaseModel):
    """Modification optionnelle du nom d'utilisateur et/ou de l'email."""

    model_config = ConfigDict(extra="forbid")

    email: EmailAddress | None = None
    username: str | None = Field(
        default=None, min_length=3, max_length=50, pattern=USERNAME_PATTERN
    )

    @field_validator("username", mode="before")
    @classmethod
    def strip_username(cls, value: Any) -> Any:
        return _strip_username(value)
