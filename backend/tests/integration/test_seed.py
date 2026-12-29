"""Tests d'intégration du seed idempotent de données fictives."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.core.config import Settings, get_settings
from app.db.seed import seed_database
from app.db.session import SessionLocal
from app.models.document import Document
from app.models.user import Role, User
from tests.integration.helpers import auth_headers, login

SEED_PASSWORDS = {
    "seed_user_a_password": "Seed-Password-A-12345!",
    "seed_user_b_password": "Seed-Password-B-12345!",
    "seed_admin_password": "Seed-Password-Admin-12345!",
}


def make_seed_settings(**overrides: object) -> Settings:
    base = get_settings()
    values: dict[str, object] = {
        "database_url": base.database_url,
        "jwt_secret": base.jwt_secret,
        "environment": "test",
        "upload_dir": base.upload_dir,
        **SEED_PASSWORDS,
    }
    values.update(overrides)
    return Settings(**values)


def test_seed_is_idempotent_and_accounts_can_login(client: TestClient) -> None:
    settings = make_seed_settings()

    with SessionLocal() as db:
        first = seed_database(db, settings)
        with SessionLocal() as verify_db:
            users = list(verify_db.scalars(select(User).order_by(User.id)))
            documents = list(verify_db.scalars(select(Document).order_by(Document.id)))
            first_hash = next(
                user for user in users if user.email == "user.a@lab.test"
            ).hashed_password

    assert first.users_created == 3
    assert first.users_existing == 0
    assert first.documents_created == 7
    assert first.documents_existing == 0
    assert [user.email for user in users] == [
        "admin@lab.test",
        "user.a@lab.test",
        "user.b@lab.test",
    ]
    assert [user.username for user in users] == ["admin", "user_a", "user_b"]
    assert [user.role for user in users] == [Role.ADMIN, Role.USER, Role.USER]
    assert all(user.hashed_password.startswith("$argon2id$") for user in users)

    user_by_id = {user.id: user for user in users}
    owner_counts: dict[str, int] = {}
    for document in documents:
        owner_counts[user_by_id[document.owner_id].email] = (
            owner_counts.get(user_by_id[document.owner_id].email, 0) + 1
        )
        stored = Path(settings.upload_dir) / document.file_path
        assert stored.is_file()
        assert document.file_size == stored.stat().st_size
        assert document.file_path == Path(document.file_path).name
    assert owner_counts == {
        "user.a@lab.test": 3,
        "user.b@lab.test": 3,
        "admin@lab.test": 1,
    }
    assert {document.content_type for document in documents} == {
        "text/plain",
        "application/pdf",
        "image/png",
        "image/jpeg",
    }

    # Deuxième exécution : aucun doublon, aucun écrasement de mot de passe.
    with SessionLocal() as db:
        second = seed_database(db, settings)
    assert second.users_created == 0
    assert second.users_existing == 3
    assert second.documents_created == 0
    assert second.documents_existing == 7
    with SessionLocal() as db:
        user_count = db.scalar(select(func.count(User.id)))
        document_count = db.scalar(select(func.count(Document.id)))
        second_hash = db.scalar(select(User.hashed_password).where(User.email == "user.a@lab.test"))
    assert user_count == 3
    assert document_count == 7
    assert second_hash == first_hash

    # Les comptes fictifs se connectent avec les mots de passe de seed.
    login_a = login(client, "user.a@lab.test", SEED_PASSWORDS["seed_user_a_password"])
    assert login_a.status_code == 200
    token_a = login_a.json()["access_token"]
    listed = client.get("/api/documents", headers=auth_headers(token_a))
    assert listed.status_code == 200
    assert len(listed.json()) == 3
    first_doc_id = listed.json()[0]["id"]
    downloaded = client.get(
        f"/api/documents/{first_doc_id}/download", headers=auth_headers(token_a)
    )
    assert downloaded.status_code == 200
    assert len(downloaded.content) > 0

    login_admin = login(client, "admin@lab.test", SEED_PASSWORDS["seed_admin_password"])
    assert login_admin.status_code == 200
    token_admin = login_admin.json()["access_token"]
    admin_documents = client.get("/api/documents", headers=auth_headers(token_admin))
    assert admin_documents.status_code == 200
    assert len(admin_documents.json()) == 7


def test_seed_refuses_missing_placeholder_or_short_passwords() -> None:
    for password in (None, "", "short", "CHANGE_ME_local_password"):
        settings = make_seed_settings(seed_admin_password=password)
        with SessionLocal() as db, pytest.raises(RuntimeError):
            seed_database(db, settings)
    with SessionLocal() as db:
        assert db.scalar(select(func.count(User.id))) == 0
        assert db.scalar(select(func.count(Document.id))) == 0
