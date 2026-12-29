"""Tests unitaires de validation et de stockage des fichiers."""

from __future__ import annotations

import asyncio
from io import BytesIO
from pathlib import Path

import pytest
from fastapi import UploadFile
from starlette.datastructures import Headers

from app.core.config import Settings
from app.services.errors import (
    BadRequestError,
    PayloadTooLargeError,
    UnsupportedMediaTypeError,
)
from app.services.storage import (
    detect_content_type,
    resolve_stored_path,
    sanitize_filename,
    store_upload,
)


def make_settings(tmp_path: Path, max_size: int = 1024) -> Settings:
    return Settings(
        database_url="postgresql+psycopg://test:test@localhost:5432/docsecure_test",
        jwt_secret="unit-test-secret-0123456789abcdef0123456789",
        environment="test",
        upload_dir=str(tmp_path),
        max_upload_size_bytes=max_size,
    )


def make_upload(filename: str, data: bytes, content_type: str) -> UploadFile:
    return UploadFile(
        BytesIO(data),
        filename=filename,
        headers=Headers({"content-type": content_type}),
    )


def test_sanitize_filename_strips_paths_and_controls() -> None:
    assert sanitize_filename("../../etc/passwd.txt") == "passwd.txt"
    assert sanitize_filename("C:\\temp\\rapport.pdf") == "rapport.pdf"
    assert sanitize_filename("bad\x00name.txt") == "badname.txt"
    assert sanitize_filename("   ") == "document"


def test_detect_content_type_signatures() -> None:
    assert detect_content_type(b"%PDF-1.7\n...") == "application/pdf"
    assert detect_content_type(b"\x89PNG\r\n\x1a\nrest") == "image/png"
    assert detect_content_type(b"\xff\xd8\xff\xe0rest") == "image/jpeg"
    assert detect_content_type("Texte UTF-8 é".encode()) == "text/plain"
    assert detect_content_type(b"\x00\x01binary") is None


def test_store_upload_accepts_txt_and_uses_uuid_name(tmp_path: Path) -> None:
    settings = make_settings(tmp_path)
    upload = make_upload("../../notes.txt", b"Contenu fictif", "text/plain")
    stored = asyncio.run(store_upload(upload, settings))
    assert stored.original_filename == "notes.txt"
    assert stored.content_type == "text/plain"
    assert stored.size == len(b"Contenu fictif")
    assert stored.internal_name.endswith(".txt")
    path = Path(settings.upload_dir) / stored.internal_name
    assert path.is_file()
    assert path.name != "notes.txt"
    assert path.read_bytes() == b"Contenu fictif"
    assert resolve_stored_path(stored.internal_name, settings) == path.resolve()


def test_store_upload_rejects_unsupported_extension(tmp_path: Path) -> None:
    upload = make_upload("script.exe", b"MZ-fake", "application/octet-stream")
    with pytest.raises(UnsupportedMediaTypeError):
        asyncio.run(store_upload(upload, make_settings(tmp_path)))


def test_store_upload_rejects_content_mismatch(tmp_path: Path) -> None:
    upload = make_upload("fake.pdf", b"pas un pdf", "application/pdf")
    with pytest.raises(UnsupportedMediaTypeError):
        asyncio.run(store_upload(upload, make_settings(tmp_path)))
    upload2 = make_upload("notes.txt", b"hello", "application/pdf")
    with pytest.raises(UnsupportedMediaTypeError):
        asyncio.run(store_upload(upload2, make_settings(tmp_path)))


def test_store_upload_rejects_empty_and_oversized(tmp_path: Path) -> None:
    empty = make_upload("empty.txt", b"", "text/plain")
    with pytest.raises(BadRequestError):
        asyncio.run(store_upload(empty, make_settings(tmp_path)))

    too_big = make_upload("big.txt", b"a" * 11, "text/plain")
    with pytest.raises(PayloadTooLargeError):
        asyncio.run(store_upload(too_big, make_settings(tmp_path, max_size=10)))


def test_resolve_stored_path_rejects_traversal(tmp_path: Path) -> None:
    settings = make_settings(tmp_path)
    with pytest.raises(ValueError):
        resolve_stored_path("../secret.txt", settings)
    with pytest.raises(ValueError):
        resolve_stored_path("sub/file.txt", settings)
