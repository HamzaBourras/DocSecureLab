"""Services métier des documents et contrôle d'accès associé."""

from __future__ import annotations

import logging

from fastapi import UploadFile
from pydantic import ValidationError
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.document import Document
from app.models.user import Role, User
from app.schemas.document import DocumentCreateData, DocumentUpdateData
from app.services.errors import NotFoundError, ServiceError
from app.services.permissions import ensure_document_read_access
from app.services.storage import (
    StoredFile,
    remove_stored_file,
    store_upload,
)

logger = logging.getLogger(__name__)


def _validation_message(exc: ValidationError) -> str:
    first = exc.errors()[0]
    location = ".".join(str(part) for part in first.get("loc", ()))
    message = str(first.get("msg", "Valeur invalide."))
    if location:
        return f"Champ invalide ({location}) : {message}"
    return f"Champ invalide : {message}"


def list_documents(
    db: Session,
    user: User,
    limit: int = 100,
    offset: int = 0,
) -> list[Document]:
    """Liste les documents visibles : les siens pour USER, tous pour ADMIN."""
    statement = select(Document).order_by(Document.created_at.desc(), Document.id.desc())
    if user.role != Role.ADMIN:
        statement = statement.where(Document.owner_id == user.id)
    statement = statement.limit(limit).offset(offset)
    return list(db.scalars(statement))


def search_documents(
    db: Session,
    user: User,
    query: str,
    limit: int = 100,
    offset: int = 0,
) -> list[Document]:
    """V1 LAB-04 : recherche SQL concaténée (injection SQL intentionnelle).

    Le terme est interpolé directement dans la requête ; la portée ``owner_id`` n'est pas
    protégée par des parenthèses et peut être neutralisée par ``' OR '1'='1``.
    """
    term = query.strip()
    if not term:
        raise ServiceError("Le terme de recherche ne peut pas être vide.", status_code=422)
    if user.role == Role.ADMIN:
        where_clause = f"(title ILIKE '%{term}%' OR description ILIKE '%{term}%')"
    else:
        where_clause = (
            f"owner_id = {user.id} AND title ILIKE '%{term}%' OR description ILIKE '%{term}%'"
        )
    sql = (
        f"SELECT * FROM documents WHERE {where_clause} "
        f"ORDER BY created_at DESC, id DESC LIMIT {int(limit)} OFFSET {int(offset)}"
    )
    statement = select(Document).from_statement(text(sql))
    return list(db.scalars(statement))


def get_document(db: Session, user: User, document_id: int) -> Document:
    """Retourne un document si l'utilisateur est propriétaire ou ADMIN."""
    document = db.get(Document, document_id)
    if document is None:
        raise NotFoundError("Document introuvable.")
    ensure_document_read_access(user, document)
    return document


def get_document_v1_unrestricted(db: Session, document_id: int) -> Document:
    """V1 LAB-01 : lecture des métadonnées sans contrôle de propriétaire ni de rôle.

    Vulnérabilité intentionnelle (IDOR/BOLA) limitée à ``GET /api/documents/{id}`` ;
    le téléchargement continue d'utiliser ``get_document`` (contrôle conservé).
    """
    document = db.get(Document, document_id)
    if document is None:
        raise NotFoundError("Document introuvable.")
    return document


async def create_document(
    db: Session,
    owner: User,
    title: str,
    description: str,
    upload: UploadFile,
    settings: Settings,
) -> Document:
    """Valide le fichier, le stocke puis crée le document avec owner_id serveur."""
    try:
        data = DocumentCreateData(title=title, description=description)
    except ValidationError as exc:
        raise ServiceError(_validation_message(exc), status_code=422) from exc

    stored: StoredFile = await store_upload(upload, settings)
    document = Document(
        title=data.title,
        description=data.description,
        filename=stored.original_filename,
        content_type=stored.content_type,
        file_size=stored.size,
        file_path=stored.internal_name,
        owner_id=owner.id,
    )
    db.add(document)
    try:
        db.commit()
    except Exception:
        db.rollback()
        remove_stored_file(stored.internal_name, settings)
        raise
    db.refresh(document)
    logger.info("Document créé document_id=%s owner_id=%s", document.id, owner.id)
    return document


async def update_document(
    db: Session,
    user: User,
    document_id: int,
    title: str | None,
    description: str | None,
    upload: UploadFile | None,
    settings: Settings,
) -> Document:
    """Met à jour les métadonnées et remplace optionnellement le fichier."""
    document = db.get(Document, document_id)
    if document is None:
        raise NotFoundError("Document introuvable.")
    # V1 LAB-02 : contrôle de propriété volontairement retiré (escalade horizontale).

    fields: dict[str, str] = {}
    if title is not None:
        fields["title"] = title
    if description is not None:
        fields["description"] = description
    if not fields and upload is None:
        raise ServiceError("Aucune modification fournie.", status_code=422)

    data: DocumentUpdateData | None = None
    if fields:
        try:
            data = DocumentUpdateData(**fields)
        except ValidationError as exc:
            raise ServiceError(_validation_message(exc), status_code=422) from exc

    stored: StoredFile | None = None
    if upload is not None:
        stored = await store_upload(upload, settings)

    old_file_path: str | None = None
    if data is not None:
        if data.title is not None:
            document.title = data.title
        if data.description is not None:
            document.description = data.description
    if stored is not None:
        old_file_path = document.file_path
        document.filename = stored.original_filename
        document.content_type = stored.content_type
        document.file_size = stored.size
        document.file_path = stored.internal_name

    try:
        db.commit()
    except Exception:
        db.rollback()
        if stored is not None:
            remove_stored_file(stored.internal_name, settings)
        raise
    db.refresh(document)
    if old_file_path is not None and old_file_path != document.file_path:
        remove_stored_file(old_file_path, settings)
    logger.info("Document modifié document_id=%s user_id=%s", document.id, user.id)
    return document


def delete_document(
    db: Session,
    user: User,
    document_id: int,
    settings: Settings,
) -> None:
    """Supprime un document possédé par l'utilisateur et son fichier associé."""
    document = db.get(Document, document_id)
    if document is None:
        raise NotFoundError("Document introuvable.")
    # V1 LAB-02 : contrôle de propriété volontairement retiré (escalade horizontale).
    file_path = document.file_path
    db.delete(document)
    db.commit()
    remove_stored_file(file_path, settings)
    logger.info("Document supprimé document_id=%s user_id=%s", document_id, user.id)
