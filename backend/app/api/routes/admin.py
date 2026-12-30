"""Routes d'administration réservées au rôle ADMIN."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.admin import ActivationUpdateRequest, AdminStats, RoleUpdateRequest
from app.schemas.user import UserRead
from app.services.admin_service import (
    get_stats,
    list_users,
    update_user_activation,
    update_user_role,
)

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_admin)],
)


@router.get(
    "/users",
    response_model=list[UserRead],
    summary="Lister les utilisateurs",
    responses={
        401: {"description": "Authentification requise."},
        403: {"description": "Rôle ADMIN requis."},
    },
)
def list_users_route(db: Annotated[Session, Depends(get_db)]) -> list[User]:
    """Retourne tous les comptes sans hachage de mot de passe."""
    return list_users(db)


@router.patch(
    "/users/{user_id}/role",
    response_model=UserRead,
    summary="Changer le rôle d'un utilisateur",
)
def update_role_route(
    user_id: int,
    data: RoleUpdateRequest,
    admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Modifie le rôle d'un autre utilisateur."""
    return update_user_role(db, admin, user_id, data.role)


@router.patch(
    "/users/{user_id}/activation",
    response_model=UserRead,
    summary="Activer ou désactiver un compte",
)
def update_activation_route(
    user_id: int,
    data: ActivationUpdateRequest,
    admin: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Active ou désactive un autre compte utilisateur."""
    return update_user_activation(db, admin, user_id, data.is_active)


@router.get(
    "/stats",
    response_model=AdminStats,
    summary="Statistiques globales",
    responses={
        401: {"description": "Authentification requise."},
        403: {"description": "Rôle ADMIN requis."},
    },
)
def stats_route(db: Annotated[Session, Depends(get_db)]) -> AdminStats:
    """Retourne les compteurs globaux d'administration."""
    return get_stats(db)
