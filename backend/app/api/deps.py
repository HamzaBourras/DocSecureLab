"""Dépendances FastAPI centralisées d'authentification et d'autorisation."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.models.user import User
from app.services.auth_service import CurrentSession, resolve_current_session
from app.services.errors import AuthenticationError
from app.services.permissions import ensure_admin

bearer_scheme = HTTPBearer(auto_error=False, scheme_name="BearerAuth")


def get_current_session(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> CurrentSession:
    """Extrait et valide le jeton Bearer de la requête."""
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise AuthenticationError("Authentification requise.")
    return resolve_current_session(credentials.credentials, db, settings)


def get_current_user(
    session: Annotated[CurrentSession, Depends(get_current_session)],
) -> User:
    """Retourne l'utilisateur authentifié et actif."""
    return session.user


def require_admin(
    user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Exige le rôle ADMIN pour les routes d'administration."""
    ensure_admin(user)
    return user
