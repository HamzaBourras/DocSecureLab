"""Configuration des tests d'intégration sur une base PostgreSQL dédiée."""

from __future__ import annotations

import os
import shutil
import tempfile
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.engine import make_url

_TEST_UPLOAD_DIR = Path(tempfile.mkdtemp(prefix="docsecure-test-uploads-"))
os.environ["UPLOAD_DIR"] = str(_TEST_UPLOAD_DIR)

from app.core.config import get_settings  # noqa: E402
from app.db.session import engine  # noqa: E402
from app.main import app  # noqa: E402

settings = get_settings()
_database_name = (make_url(settings.database_url).database or "").lower()
if "test" not in _database_name:
    raise RuntimeError(
        "Tests d'intégration refusés : la base cible doit contenir 'test' dans son nom "
        "(base temporaire ou de CI uniquement)."
    )
if settings.environment.lower() in {"prod", "production"}:
    raise RuntimeError("Tests d'intégration refusés en environnement de production.")


@pytest.fixture(scope="session", autouse=True)
def cleanup_upload_dir() -> Generator[None, None, None]:
    yield
    shutil.rmtree(_TEST_UPLOAD_DIR, ignore_errors=True)


@pytest.fixture(autouse=True)
def reset_database_and_uploads() -> Generator[None, None, None]:
    with engine.begin() as connection:
        connection.execute(
            text(
                "TRUNCATE TABLE documents, revoked_tokens, login_attempts, users "
                "RESTART IDENTITY CASCADE"
            )
        )
    for path in Path(settings.upload_dir).iterdir():
        if path.is_file():
            path.unlink()
    yield


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client
