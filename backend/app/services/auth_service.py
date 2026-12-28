"""Services d'inscription, connexion, déconnexion et profil."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import hash_password, verify_dummy_password, verify_password
from app.models.login_attempt import LoginAttempt
from app.models.revoked_token import RevokedToken
from app.models.user import Role, User
from app.schemas.auth import LoginRequest
from app.schemas.user import ProfileUpdateRequest, RegisterRequest
from app.services.errors import AuthenticationError, ConflictError, RateLimitError
from app.services.token_service import TokenError, create_access_token, decode_access_token

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CurrentSession:
    """Contexte d'une requête authentifiée (utilisateur + jeton courant)."""

    user: User
    jti: str
    expires_at: datetime


def register_user(db: Session, data: RegisterRequest) -> User:
    """Crée un compte USER actif ; email et username doivent être uniques."""
    existing = db.scalar(
        select(User).where(or_(User.email == data.email, User.username == data.username))
    )
    if existing is not None:
        raise ConflictError("Email ou nom d'utilisateur déjà utilisé.")

    user = User(
        email=data.email,
        username=data.username,
        hashed_password=hash_password(data.password),
        role=Role.USER,
        is_active=True,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Email ou nom d'utilisateur déjà utilisé.") from exc
    db.refresh(user)
    logger.info("Compte créé user_id=%s", user.id)
    return user


def authenticate_user(
    db: Session,
    data: LoginRequest,
    client_ip: str,
    settings: Settings,
) -> tuple[User, str, int]:
    """Vérifie les identifiants, applique la limitation et retourne user, jeton, durée."""
    email = data.email
    window_start = datetime.now(UTC) - timedelta(minutes=settings.login_window_minutes)

    failure_filter = (
        LoginAttempt.success.is_(False),
        LoginAttempt.attempted_at >= window_start,
    )
    email_failures = db.scalar(
        select(func.count(LoginAttempt.id)).where(LoginAttempt.email == email, *failure_filter)
    )
    ip_failures = db.scalar(
        select(func.count(LoginAttempt.id)).where(LoginAttempt.ip == client_ip, *failure_filter)
    )
    if (email_failures or 0) >= settings.login_max_attempts or (
        ip_failures or 0
    ) >= settings.login_max_attempts:
        logger.warning("Connexion bloquée par limitation de tentatives ip=%s", client_ip)
        raise RateLimitError(
            "Trop de tentatives de connexion. Réessayez plus tard.",
            retry_after_seconds=settings.login_window_minutes * 60,
        )

    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        verify_dummy_password(data.password)
        authenticated = False
    else:
        password_ok = verify_password(data.password, user.hashed_password)
        authenticated = bool(password_ok and user.is_active)

    attempt = LoginAttempt(email=email, ip=client_ip, success=authenticated)
    db.add(attempt)
    db.commit()

    if not authenticated or user is None:
        logger.info("Échec de connexion ip=%s", client_ip)
        raise AuthenticationError("Email ou mot de passe incorrect.")

    token, expires_in = create_access_token(user, settings)
    logger.info("Connexion réussie user_id=%s ip=%s", user.id, client_ip)
    return user, token, expires_in


def resolve_current_session(token: str, db: Session, settings: Settings) -> CurrentSession:
    """Valide le JWT, la révocation, l'utilisateur actif et la cohérence du rôle."""
    try:
        payload = decode_access_token(token, settings)
    except TokenError as exc:
        raise AuthenticationError("Jeton invalide ou expiré.") from exc

    if db.get(RevokedToken, payload.jti) is not None:
        raise AuthenticationError("Jeton révoqué.")

    user = db.get(User, payload.user_id)
    if user is None or not user.is_active or user.role != payload.role:
        raise AuthenticationError("Jeton invalide ou expiré.")

    return CurrentSession(user=user, jti=payload.jti, expires_at=payload.expires_at)


def logout_session(db: Session, session: CurrentSession) -> None:
    """Révoque le jeton courant de manière idempotente."""
    if db.get(RevokedToken, session.jti) is not None:
        return
    db.add(
        RevokedToken(
            jti=session.jti,
            user_id=session.user.id,
            expires_at=session.expires_at,
        )
    )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()


def update_profile(db: Session, user: User, data: ProfileUpdateRequest) -> User:
    """Met à jour le username et/ou l'email sans autoriser de doublon."""
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    if not changes:
        return user

    if "email" in changes and changes["email"] != user.email:
        conflict = db.scalar(select(User).where(User.email == changes["email"], User.id != user.id))
        if conflict is not None:
            raise ConflictError("Email déjà utilisé.")
    if "username" in changes and changes["username"] != user.username:
        conflict = db.scalar(
            select(User).where(User.username == changes["username"], User.id != user.id)
        )
        if conflict is not None:
            raise ConflictError("Nom d'utilisateur déjà utilisé.")

    for field, value in changes.items():
        setattr(user, field, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Email ou nom d'utilisateur déjà utilisé.") from exc
    db.refresh(user)
    return user
