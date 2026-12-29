"""Validation et stockage local sécurisé des fichiers téléversés."""

from __future__ import annotations

import logging
import os
import uuid
from dataclasses import dataclass
from pathlib import Path

from fastapi import UploadFile

from app.core.config import Settings
from app.services.errors import (
    BadRequestError,
    PayloadTooLargeError,
    UnsupportedMediaTypeError,
)

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS: dict[str, str] = {
    ".pdf": "application/pdf",
    ".txt": "text/plain",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}
CANONICAL_EXTENSIONS: dict[str, str] = {
    "application/pdf": ".pdf",
    "text/plain": ".txt",
    "image/png": ".png",
    "image/jpeg": ".jpg",
}
UNSUPPORTED_MESSAGE = "Type de fichier non autorisé. Formats acceptés : PDF, TXT, PNG, JPEG."
_READ_CHUNK_SIZE = 1024 * 1024


@dataclass(frozen=True)
class StoredFile:
    """Métadonnées d'un fichier validé et stocké sous un nom interne UUID."""

    internal_name: str
    original_filename: str
    content_type: str
    size: int


def sanitize_filename(raw_filename: str) -> str:
    """Extrait un nom d'affichage sûr, sans chemin ni caractère de contrôle."""
    candidate = raw_filename.replace("\\", "/").rsplit("/", 1)[-1]
    candidate = "".join(char for char in candidate if char >= " " and char != "\x7f").strip()
    if not candidate:
        candidate = "document"
    if len(candidate) > 255:
        suffix = Path(candidate).suffix
        stem = candidate[: 255 - len(suffix)]
        candidate = f"{stem}{suffix}"
    return candidate


def detect_content_type(data: bytes) -> str | None:
    """Détermine le type réel à partir des octets du fichier."""
    if data.startswith(b"%PDF-"):
        return "application/pdf"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if b"\x00" not in data:
        try:
            data.decode("utf-8-sig")
            return "text/plain"
        except UnicodeDecodeError:
            return None
    return None


async def _read_upload_limited(upload: UploadFile, max_size: int) -> bytes:
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await upload.read(_READ_CHUNK_SIZE)
        if not chunk:
            break
        total += len(chunk)
        if total > max_size:
            raise PayloadTooLargeError(
                f"Fichier trop volumineux ({max_size // (1024 * 1024)} Mo maximum)."
            )
        chunks.append(chunk)
    return b"".join(chunks)


def _resolve_base_dir(settings: Settings) -> Path:
    base = Path(settings.upload_dir).resolve()
    base.mkdir(parents=True, exist_ok=True)
    return base


def resolve_stored_path(file_path: str, settings: Settings) -> Path:
    """Résout un nom interne en vérifiant qu'il reste dans le répertoire d'upload."""
    if not file_path or Path(file_path).name != file_path or file_path in {".", ".."}:
        raise ValueError("Nom de stockage invalide.")
    base = Path(settings.upload_dir).resolve()
    candidate = (base / file_path).resolve()
    if candidate.parent != base:
        raise ValueError("Chemin de stockage hors du répertoire autorisé.")
    return candidate


async def store_upload(upload: UploadFile, settings: Settings) -> StoredFile:
    """Valide le fichier (nom, extension, contenu, type, taille) puis l'écrit."""
    if not upload.filename:
        raise BadRequestError("Nom de fichier manquant.")

    display_name = sanitize_filename(upload.filename)
    suffix = Path(display_name).suffix.lower()
    expected_type = ALLOWED_EXTENSIONS.get(suffix)
    if expected_type is None:
        raise UnsupportedMediaTypeError(UNSUPPORTED_MESSAGE)

    data = await _read_upload_limited(upload, settings.max_upload_size_bytes)
    if not data:
        raise BadRequestError("Le fichier est vide.")

    detected_type = detect_content_type(data)
    if detected_type is None:
        raise UnsupportedMediaTypeError("Contenu de fichier non reconnu ou non autorisé.")
    if detected_type != expected_type:
        raise UnsupportedMediaTypeError("Le contenu du fichier ne correspond pas à son extension.")

    declared_type = (upload.content_type or "").split(";", 1)[0].strip().lower()
    if declared_type and declared_type != "application/octet-stream":
        if declared_type != detected_type:
            raise UnsupportedMediaTypeError("Le type déclaré ne correspond pas au contenu.")

    extension = CANONICAL_EXTENSIONS[detected_type]
    internal_name = f"{uuid.uuid4()}{extension}"
    base = _resolve_base_dir(settings)
    if (base / internal_name).resolve().parent != base:
        raise ValueError("Nom de stockage invalide.")

    temp_path = base / f".{uuid.uuid4().hex}.tmp"
    final_path = base / internal_name
    try:
        with temp_path.open("xb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, final_path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise

    return StoredFile(
        internal_name=internal_name,
        original_filename=display_name,
        content_type=detected_type,
        size=len(data),
    )


def remove_stored_file(file_path: str, settings: Settings) -> None:
    """Supprime un fichier stocké sans jamais sortir du répertoire d'upload."""
    try:
        path = resolve_stored_path(file_path, settings)
        path.unlink(missing_ok=True)
    except (ValueError, OSError):
        logger.warning("Impossible de supprimer un fichier stocké interne.")
