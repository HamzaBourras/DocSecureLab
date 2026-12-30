"""Routes d'authentification et de profil utilisateur."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_session, get_current_user
from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import ProfileUpdateRequest, RegisterRequest, UserRead
from app.services.auth_service import (
    CurrentSession,
    authenticate_user,
    logout_session,
    register_user,
    update_profile,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Inscription d'un utilisateur",
)
def register(
    data: RegisterRequest,
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Crée un compte avec le rôle USER imposé par le serveur."""
    return register_user(db, data)


@router.post("/login", response_model=TokenResponse, summary="Connexion")
def login(
    data: LoginRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> TokenResponse:
    """Authentifie un utilisateur et retourne un JWT d'accès de courte durée."""
    client_ip = request.client.host if request.client else "inconnu"
    _, token, expires_in = authenticate_user(db, data, client_ip, settings)
    return TokenResponse(access_token=token, expires_in=expires_in)


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Déconnexion et révocation du jeton courant",
)
def logout(
    current: Annotated[CurrentSession, Depends(get_current_session)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    """Révoque le jti du jeton courant dans revoked_tokens."""
    logout_session(db, current)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/me",
    response_model=UserRead,
    summary="Profil de l'utilisateur connecté",
    responses={401: {"description": "Authentification requise."}},
)
def read_profile(
    user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Retourne le profil public de l'utilisateur authentifié."""
    return user


@router.patch("/me", response_model=UserRead, summary="Modifier son profil")
def modify_profile(
    data: ProfileUpdateRequest,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Met à jour le username et/ou l'email de l'utilisateur connecté."""
    return update_profile(db, user, data)
