"""Routes REST de gestion des documents et de leurs fichiers."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Path, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_session
from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.models.document import Document
from app.schemas.document import DocumentRead
from app.services.auth_service import CurrentSession
from app.services.document_service import (
    create_document,
    delete_document,
    get_document,
    list_documents,
    search_documents,
    update_document,
)
from app.services.errors import NotFoundError
from app.services.storage import resolve_stored_path

router = APIRouter(prefix="/documents", tags=["documents"])
DocumentId = Annotated[int, Path(ge=1, le=2_147_483_647)]


@router.get(
    "",
    response_model=list[DocumentRead],
    summary="Lister les documents",
    responses={401: {"description": "Authentification requise."}},
)
def list_documents_route(
    current: Annotated[CurrentSession, Depends(get_current_session)],
    db: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
    offset: Annotated[int, Query(ge=0, le=1_000_000)] = 0,
) -> list[Document]:
    """Liste les documents de l'utilisateur (tous en lecture pour un ADMIN)."""
    return list_documents(db, current.user, limit=limit, offset=offset)


@router.post(
    "",
    response_model=DocumentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un document avec un fichier",
)
async def create_document_route(
    title: Annotated[str, Form(min_length=1, max_length=200)],
    file: Annotated[UploadFile, File()],
    current: Annotated[CurrentSession, Depends(get_current_session)],
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    description: Annotated[str, Form(max_length=2000)] = "",
) -> Document:
    """Crée un document ; owner_id est toujours celui de l'utilisateur courant."""
    return await create_document(
        db=db,
        owner=current.user,
        title=title,
        description=description,
        upload=file,
        settings=settings,
    )


@router.get(
    "/search",
    response_model=list[DocumentRead],
    summary="Rechercher dans les documents accessibles",
    responses={401: {"description": "Authentification requise."}},
)
def search_documents_route(
    q: Annotated[str, Query(min_length=1, max_length=100)],
    current: Annotated[CurrentSession, Depends(get_current_session)],
    db: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
    offset: Annotated[int, Query(ge=0, le=1_000_000)] = 0,
) -> list[Document]:
    """Recherche paramétrée dans le titre et la description."""
    return search_documents(db, current.user, q, limit=limit, offset=offset)


@router.get(
    "/{document_id}",
    response_model=DocumentRead,
    summary="Consulter un document",
    responses={
        401: {"description": "Authentification requise."},
        403: {"description": "Accès interdit."},
        404: {"description": "Document introuvable."},
    },
)
def read_document_route(
    document_id: DocumentId,
    current: Annotated[CurrentSession, Depends(get_current_session)],
    db: Annotated[Session, Depends(get_db)],
) -> Document:
    """Retourne les métadonnées d'un document accessible."""
    return get_document(db, current.user, document_id)


@router.put(
    "/{document_id}",
    response_model=DocumentRead,
    summary="Modifier un document possédé",
    responses={
        401: {"description": "Authentification requise."},
        403: {"description": "Modification interdite."},
        404: {"description": "Document introuvable."},
    },
)
async def update_document_route(
    document_id: DocumentId,
    current: Annotated[CurrentSession, Depends(get_current_session)],
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    title: Annotated[str | None, Form()] = None,
    description: Annotated[str | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
) -> Document:
    """Modifie titre/description et remplace optionnellement le fichier."""
    return await update_document(
        db=db,
        user=current.user,
        document_id=document_id,
        title=title,
        description=description,
        upload=file,
        settings=settings,
    )


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un document possédé",
    responses={
        401: {"description": "Authentification requise."},
        403: {"description": "Suppression interdite."},
        404: {"description": "Document introuvable."},
    },
)
def delete_document_route(
    document_id: DocumentId,
    current: Annotated[CurrentSession, Depends(get_current_session)],
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> None:
    """Supprime le document et son fichier stocké."""
    delete_document(db, current.user, document_id, settings)


@router.get(
    "/{document_id}/download",
    response_class=FileResponse,
    summary="Télécharger le fichier d'un document accessible",
    responses={
        401: {"description": "Authentification requise."},
        403: {"description": "Accès interdit."},
        404: {"description": "Fichier introuvable."},
    },
)
def download_document_route(
    document_id: DocumentId,
    current: Annotated[CurrentSession, Depends(get_current_session)],
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> FileResponse:
    """Sert le fichier via une route authentifiée et autorisée."""
    document = get_document(db, current.user, document_id)
    try:
        path = resolve_stored_path(document.file_path, settings)
    except ValueError as exc:
        raise NotFoundError("Fichier introuvable.") from exc
    if not path.is_file():
        raise NotFoundError("Fichier introuvable.")
    return FileResponse(
        path=path,
        media_type=document.content_type,
        filename=document.filename,
        headers={
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
        },
    )
