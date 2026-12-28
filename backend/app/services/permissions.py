"""Règles d'autorisation centralisées et réutilisables."""

from __future__ import annotations

from app.models.document import Document
from app.models.user import Role, User
from app.services.errors import ForbiddenError


def ensure_admin(user: User) -> None:
    """Vérifie que l'utilisateur possède le rôle ADMIN."""
    if user.role != Role.ADMIN:
        raise ForbiddenError("Accès réservé aux administrateurs.")


def can_read_document(user: User, document: Document) -> bool:
    """Un propriétaire ou un ADMIN peut lire un document."""
    return document.owner_id == user.id or user.role == Role.ADMIN


def ensure_document_read_access(user: User, document: Document) -> None:
    """Refuse la lecture d'un document à un utilisateur non autorisé."""
    if not can_read_document(user, document):
        raise ForbiddenError("Accès à ce document non autorisé.")


def ensure_document_ownership(user: User, document: Document) -> None:
    """Seul le propriétaire peut modifier ou supprimer un document, y compris ADMIN."""
    if document.owner_id != user.id:
        raise ForbiddenError("Modification ou suppression de ce document non autorisée.")
