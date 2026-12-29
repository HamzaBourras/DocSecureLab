"""Schémas Pydantic des opérations d'administration."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from app.models.user import Role


class RoleUpdateRequest(BaseModel):
    """Nouveau rôle d'un utilisateur."""

    model_config = ConfigDict(extra="forbid")

    role: Role


class ActivationUpdateRequest(BaseModel):
    """Nouvel état d'activation d'un compte."""

    model_config = ConfigDict(extra="forbid")

    is_active: bool


class AdminStats(BaseModel):
    """Statistiques globales fictives de l'application."""

    total_users: int
    active_users: int
    admin_users: int
    total_documents: int
