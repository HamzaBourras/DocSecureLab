"""Services d'administration des utilisateurs et statistiques globales."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.user import Role, User
from app.schemas.admin import AdminStats
from app.services.errors import BadRequestError, NotFoundError


def list_users(db: Session) -> list[User]:
    """Retourne tous les comptes, sans donnée secrète."""
    return list(db.scalars(select(User).order_by(User.id)))


def _get_target_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise NotFoundError("Utilisateur introuvable.")
    return user


def update_user_role(db: Session, actor: User, target_id: int, role: Role) -> User:
    """Change le rôle d'un autre utilisateur ; un ADMIN ne peut pas modifier le sien."""
    target = _get_target_user(db, target_id)
    if target.id == actor.id:
        raise BadRequestError("Vous ne pouvez pas modifier votre propre rôle.")
    target.role = role
    db.commit()
    db.refresh(target)
    return target


def update_user_activation(
    db: Session,
    actor: User,
    target_id: int,
    is_active: bool,
) -> User:
    """Active/désactive un autre compte ; un ADMIN ne peut pas se désactiver lui-même."""
    target = _get_target_user(db, target_id)
    if target.id == actor.id and not is_active:
        raise BadRequestError("Vous ne pouvez pas désactiver votre propre compte.")
    target.is_active = is_active
    db.commit()
    db.refresh(target)
    return target


def get_stats(db: Session) -> AdminStats:
    """Calcule les compteurs globaux d'administration."""
    total_users = int(db.scalar(select(func.count(User.id))) or 0)
    active_users = int(db.scalar(select(func.count(User.id)).where(User.is_active.is_(True))) or 0)
    admin_users = int(db.scalar(select(func.count(User.id)).where(User.role == Role.ADMIN)) or 0)
    total_documents = int(db.scalar(select(func.count(Document.id))) or 0)
    return AdminStats(
        total_users=total_users,
        active_users=active_users,
        admin_users=admin_users,
        total_documents=total_documents,
    )
