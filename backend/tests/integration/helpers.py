"""Fonctions utilitaires partagées par les tests d'intégration."""

from __future__ import annotations

from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.user import Role, User

DEFAULT_PASSWORD = "TestPassword-12345!"


def register(
    client: TestClient,
    email: str,
    username: str,
    password: str = DEFAULT_PASSWORD,
) -> Response:
    return client.post(
        "/api/auth/register",
        json={"email": email, "username": username, "password": password},
    )


def login(client: TestClient, email: str, password: str = DEFAULT_PASSWORD) -> Response:
    return client.post("/api/auth/login", json={"email": email, "password": password})


def token_for(client: TestClient, email: str, password: str = DEFAULT_PASSWORD) -> str:
    response = login(client, email, password)
    assert response.status_code == 200, response.text
    return str(response.json()["access_token"])


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def create_user_session(
    client: TestClient,
    email: str,
    username: str,
    password: str = DEFAULT_PASSWORD,
) -> tuple[dict[str, object], str]:
    response = register(client, email, username, password)
    assert response.status_code == 201, response.text
    return response.json(), token_for(client, email, password)


def promote_to_admin(email: str) -> None:
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email))
        assert user is not None
        user.role = Role.ADMIN
        db.commit()


def create_document(
    client: TestClient,
    token: str,
    *,
    title: str = "Document de test",
    description: str = "Description fictive",
    filename: str = "note.txt",
    content: bytes = b"Contenu fictif du document",
    content_type: str = "text/plain",
    extra_data: dict[str, str] | None = None,
) -> Response:
    data: dict[str, str] = {"title": title, "description": description}
    if extra_data:
        data.update(extra_data)
    return client.post(
        "/api/documents",
        headers=auth_headers(token),
        data=data,
        files={"file": (filename, content, content_type)},
    )


def update_document(
    client: TestClient,
    token: str,
    document_id: int,
    *,
    data: dict[str, str] | None = None,
    file: tuple[str, bytes, str] | None = None,
) -> Response:
    return client.put(
        f"/api/documents/{document_id}",
        headers=auth_headers(token),
        data=data or {},
        files={"file": file} if file is not None else None,
    )
