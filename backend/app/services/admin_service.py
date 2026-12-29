"""Services d'administration des utilisateurs et statistiques globales."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.user import Role, User
from app.schemas.admin import AdminStats
from app.services.errors import NotFoundError


def list_users(db: Session) -> list[User]:
    """Retourne tous les comptes, sans donnée secrète."""
    return list(db.scalars(select(User).order_by(User.id)))


def _get_target_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise NotFoundError("Utilisateur introuvable.")
    return user


def update_user_role(db: Session, actor: User, target_id: int, role: Role) -> User:
    """Change le rôle d'un utilisateur (V1 LAB-03 : auto-modification autorisée)."""
    del actor  # V1 LAB-03 : aucun contrôle de l'acteur.
    target = _get_target_user(db, target_id)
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
    """Active/désactive un compte (V1 LAB-03 : auto-désactivation autorisée)."""
    del actor  # V1 LAB-03 : aucun contrôle de l'acteur.
    target = _get_target_user(db, target_id)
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
