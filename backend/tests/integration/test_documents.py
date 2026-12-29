"""Tests d'intégration des documents, du stockage et des contrôles d'accès."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import get_settings
from tests.integration.helpers import (
    auth_headers,
    create_document,
    create_user_session,
    promote_to_admin,
    token_for,
    update_document,
)

PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"fake-png-content"


def test_create_list_read_and_internal_storage(client: TestClient) -> None:
    settings = get_settings()
    user_a, token_a = create_user_session(client, "doc.a@lab.test", "doc_user_a")
    _, token_b = create_user_session(client, "doc.b@lab.test", "doc_user_b")

    content = b"Contenu fictif confidentiel."
    created = create_document(
        client,
        token_a,
        title="  Rapport confidentiel  ",
        description="  Description du rapport  ",
        filename="../../Note de test.txt",
        content=content,
        extra_data={"owner_id": "999", "file_path": "/tmp/pirate.txt"},
    )
    assert created.status_code == 201, created.text
    document = created.json()
    document_id = int(document["id"])
    assert document["title"] == "Rapport confidentiel"
    assert document["description"] == "Description du rapport"
    assert document["filename"] == "Note de test.txt"
    assert document["content_type"] == "text/plain"
    assert document["file_size"] == len(content)
    assert document["owner_id"] == user_a["id"]

    listed = client.get("/api/documents", headers=auth_headers(token_a))
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [document_id]
    other_list = client.get("/api/documents", headers=auth_headers(token_b))
    assert other_list.status_code == 200
    assert other_list.json() == []

    detail = client.get(f"/api/documents/{document_id}", headers=auth_headers(token_a))
    assert detail.status_code == 200
    assert detail.json()["id"] == document_id

    with_session_files = list(Path(settings.upload_dir).iterdir())
    assert len(with_session_files) == 1
    stored_file = with_session_files[0]
    assert stored_file.name != "Note de test.txt"
    assert stored_file.suffix == ".txt"
    assert stored_file.read_bytes() == content


def test_ownership_and_admin_read_only_rules(client: TestClient) -> None:
    """Comportement V1 : LAB-01/LAB-02 autorisent l'accès croisé, le reste est conservé."""
    _, token_a = create_user_session(client, "owner.a@lab.test", "owner_a")
    _, token_b = create_user_session(client, "owner.b@lab.test", "owner_b")
    create_user_session(client, "admin@lab.test", "admin_user")
    promote_to_admin("admin@lab.test")
    token_admin = token_for(client, "admin@lab.test")

    doc_a = create_document(client, token_a, title="Document A").json()
    doc_a_id = int(doc_a["id"])
    doc_a_delete = create_document(client, token_a, title="Document A à supprimer").json()
    doc_a_delete_id = int(doc_a_delete["id"])
    doc_a_admin_delete = create_document(client, token_a, title="Document A admin").json()
    doc_a_admin_delete_id = int(doc_a_admin_delete["id"])

    # V1 LAB-01 : B peut lire les métadonnées du document de A (IDOR/BOLA intentionnel).
    assert (
        client.get(f"/api/documents/{doc_a_id}", headers=auth_headers(token_b)).status_code == 200
    )
    # V1 LAB-02 : B peut modifier et supprimer les documents de A (escalade horizontale).
    hijacked = update_document(client, token_b, doc_a_id, data={"title": "Piraté par B"})
    assert hijacked.status_code == 200
    assert hijacked.json()["title"] == "Piraté par B"
    assert (
        client.delete(
            f"/api/documents/{doc_a_delete_id}", headers=auth_headers(token_b)
        ).status_code
        == 204
    )
    # Le téléchargement reste protégé (hors périmètre de LAB-01/LAB-02).
    assert (
        client.get(f"/api/documents/{doc_a_id}/download", headers=auth_headers(token_b)).status_code
        == 403
    )

    # ADMIN peut lire et télécharger ; en V1 il peut aussi modifier/supprimer (LAB-02).
    assert (
        client.get(f"/api/documents/{doc_a_id}", headers=auth_headers(token_admin)).status_code
        == 200
    )
    assert (
        client.get(
            f"/api/documents/{doc_a_id}/download", headers=auth_headers(token_admin)
        ).status_code
        == 200
    )
    assert (
        update_document(client, token_admin, doc_a_id, data={"title": "Admin edit"}).status_code
        == 200
    )
    assert (
        client.delete(
            f"/api/documents/{doc_a_admin_delete_id}", headers=auth_headers(token_admin)
        ).status_code
        == 204
    )

    after_attempts = client.get(f"/api/documents/{doc_a_id}", headers=auth_headers(token_a))
    assert after_attempts.status_code == 200
    assert after_attempts.json()["title"] == "Admin edit"

    # La liste ADMIN inclut tous les documents.
    admin_list = client.get("/api/documents", headers=auth_headers(token_admin))
    assert admin_list.status_code == 200
    assert doc_a_id in [item["id"] for item in admin_list.json()]
    assert doc_a_delete_id not in [item["id"] for item in admin_list.json()]

    # ADMIN peut gérer ses propres documents.
    admin_doc = create_document(client, token_admin, title="Document admin")
    assert admin_doc.status_code == 201
    admin_doc_id = int(admin_doc.json()["id"])
    assert (
        update_document(
            client, token_admin, admin_doc_id, data={"description": "Modifié par admin"}
        ).status_code
        == 200
    )
    assert (
        client.delete(
            f"/api/documents/{admin_doc_id}", headers=auth_headers(token_admin)
        ).status_code
        == 204
    )

    # A reste propriétaire de son document et peut le modifier/supprimer.
    assert (
        update_document(client, token_a, doc_a_id, data={"title": "Document A v2"}).status_code
        == 200
    )
    assert (
        client.delete(f"/api/documents/{doc_a_id}", headers=auth_headers(token_a)).status_code
        == 204
    )


def test_update_metadata_and_replace_file(client: TestClient) -> None:
    settings = get_settings()
    _, token = create_user_session(client, "update@lab.test", "update_user")
    created = create_document(
        client,
        token,
        title="Titre initial",
        description="Description initiale",
        filename="initial.txt",
        content=b"version initiale",
    )
    assert created.status_code == 201
    document_id = int(created.json()["id"])
    files_after_create = {path.name for path in Path(settings.upload_dir).iterdir()}
    assert len(files_after_create) == 1
    old_internal = files_after_create.pop()

    metadata_update = update_document(
        client,
        token,
        document_id,
        data={"title": "Titre modifié", "description": "Description modifiée"},
    )
    assert metadata_update.status_code == 200
    assert metadata_update.json()["title"] == "Titre modifié"
    assert metadata_update.json()["description"] == "Description modifiée"
    assert metadata_update.json()["filename"] == "initial.txt"
    assert old_internal in {path.name for path in Path(settings.upload_dir).iterdir()}

    file_update = update_document(
        client,
        token,
        document_id,
        file=("nouvelle-image.png", PNG_BYTES, "image/png"),
    )
    assert file_update.status_code == 200
    updated = file_update.json()
    assert updated["filename"] == "nouvelle-image.png"
    assert updated["content_type"] == "image/png"
    assert updated["file_size"] == len(PNG_BYTES)
    current_files = {path.name for path in Path(settings.upload_dir).iterdir()}
    assert len(current_files) == 1
    assert old_internal not in current_files
    new_internal = next(iter(current_files))
    assert new_internal.endswith(".png")
    assert (Path(settings.upload_dir) / new_internal).read_bytes() == PNG_BYTES

    invalid_replacement = update_document(
        client,
        token,
        document_id,
        file=("faux.pdf", b"pas un pdf", "application/pdf"),
    )
    assert invalid_replacement.status_code == 415
    unchanged = client.get(f"/api/documents/{document_id}", headers=auth_headers(token))
    assert unchanged.status_code == 200
    assert unchanged.json()["filename"] == "nouvelle-image.png"
    assert {path.name for path in Path(settings.upload_dir).iterdir()} == {new_internal}

    no_change = update_document(client, token, document_id)
    assert no_change.status_code == 422
    invalid_title = update_document(client, token, document_id, data={"title": "   "})
    assert invalid_title.status_code == 422


def test_delete_removes_database_row_and_file(client: TestClient) -> None:
    settings = get_settings()
    _, token_a = create_user_session(client, "delete.a@lab.test", "delete_a")
    create_user_session(client, "delete.b@lab.test", "delete_b")
    created = create_document(client, token_a, title="À supprimer")
    assert created.status_code == 201
    document_id = int(created.json()["id"])
    stored_files = list(Path(settings.upload_dir).iterdir())
    assert len(stored_files) == 1
    stored_file = stored_files[0]

    # V1 LAB-02 : la suppression par user.b est couverte par test_v1_lab02 ; ici on vérifie
    # la suppression légitime par le propriétaire.
    deleted = client.delete(f"/api/documents/{document_id}", headers=auth_headers(token_a))
    assert deleted.status_code == 204
    assert not stored_file.exists()
    assert (
        client.get(f"/api/documents/{document_id}", headers=auth_headers(token_a)).status_code
        == 404
    )
    assert (
        client.delete(f"/api/documents/{document_id}", headers=auth_headers(token_a)).status_code
        == 404
    )


def test_upload_validation_rules(client: TestClient) -> None:
    settings = get_settings()
    _, token = create_user_session(client, "upload@lab.test", "upload_user")

    missing_file = client.post(
        "/api/documents",
        headers=auth_headers(token),
        data={"title": "Sans fichier", "description": ""},
    )
    assert missing_file.status_code == 422

    unsupported = create_document(
        client,
        token,
        filename="script.exe",
        content=b"MZ-fake-binary",
        content_type="application/octet-stream",
    )
    assert unsupported.status_code == 415

    mismatch = create_document(
        client,
        token,
        filename="faux.pdf",
        content=b"Ceci est du texte",
        content_type="application/pdf",
    )
    assert mismatch.status_code == 415

    empty = create_document(
        client,
        token,
        filename="vide.txt",
        content=b"",
        content_type="text/plain",
    )
    assert empty.status_code == 400

    oversized = create_document(
        client,
        token,
        filename="enorme.txt",
        content=b"a" * (settings.max_upload_size_bytes + 1),
        content_type="text/plain",
    )
    assert oversized.status_code == 413

    no_extension = create_document(
        client,
        token,
        filename="sansex",
        content=b"texte",
        content_type="text/plain",
    )
    assert no_extension.status_code == 415

    assert list(Path(settings.upload_dir).iterdir()) == []


def test_search_is_parameterized_and_scoped(client: TestClient) -> None:
    """V1 LAB-04 : la recherche normale reste filtrée mais l'injection SQL expose tout."""
    _, token_a = create_user_session(client, "search.a@lab.test", "search_a")
    _, token_b = create_user_session(client, "search.b@lab.test", "search_b")
    create_user_session(client, "search.admin@lab.test", "search_admin")
    promote_to_admin("search.admin@lab.test")
    token_admin = token_for(client, "search.admin@lab.test")

    assert create_document(client, token_a, title="Contrat alpha").status_code == 201
    assert create_document(client, token_a, title="Notes internes").status_code == 201
    assert create_document(client, token_b, title="Contrat beta").status_code == 201

    result_a = client.get(
        "/api/documents/search",
        params={"q": "contrat"},
        headers=auth_headers(token_a),
    )
    assert result_a.status_code == 200
    assert [item["title"] for item in result_a.json()] == ["Contrat alpha"]

    result_b = client.get(
        "/api/documents/search",
        params={"q": "contrat"},
        headers=auth_headers(token_b),
    )
    assert result_b.status_code == 200
    assert [item["title"] for item in result_b.json()] == ["Contrat beta"]

    result_admin = client.get(
        "/api/documents/search",
        params={"q": "contrat"},
        headers=auth_headers(token_admin),
    )
    assert result_admin.status_code == 200
    assert {item["title"] for item in result_admin.json()} == {"Contrat alpha", "Contrat beta"}

    # V1 LAB-04 : la charge neutralise la portée et retourne les documents d'autres comptes.
    injection = client.get(
        "/api/documents/search",
        params={"q": "' OR '1'='1"},
        headers=auth_headers(token_a),
    )
    assert injection.status_code == 200
    assert {item["title"] for item in injection.json()} >= {"Contrat alpha", "Contrat beta"}

    # V1 LAB-04 : le joker SQL brut ``%`` n'est plus échappé et expose aussi d'autres comptes.
    wildcard = client.get(
        "/api/documents/search",
        params={"q": "%"},
        headers=auth_headers(token_a),
    )
    assert wildcard.status_code == 200
    assert "Contrat beta" in {item["title"] for item in wildcard.json()}

    blank = client.get(
        "/api/documents/search",
        params={"q": "   "},
        headers=auth_headers(token_a),
    )
    assert blank.status_code == 422

    assert client.get("/api/documents/search", params={"q": "contrat"}).status_code == 401


def test_download_content_and_headers(client: TestClient) -> None:
    _, token_a = create_user_session(client, "download.a@lab.test", "download_a")
    _, token_b = create_user_session(client, "download.b@lab.test", "download_b")
    created = create_document(
        client,
        token_a,
        title="Téléchargement",
        filename="rapport.txt",
        content=b"Contenu telechargeable",
    )
    assert created.status_code == 201
    document_id = int(created.json()["id"])

    response = client.get(
        f"/api/documents/{document_id}/download",
        headers=auth_headers(token_a),
    )
    assert response.status_code == 200
    assert response.content == b"Contenu telechargeable"
    assert response.headers["content-type"].startswith("text/plain")
    assert "rapport.txt" in response.headers["content-disposition"]
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["cache-control"] == "no-store"

    assert (
        client.get(
            f"/api/documents/{document_id}/download", headers=auth_headers(token_b)
        ).status_code
        == 403
    )
    assert client.get(f"/api/documents/{document_id}/download").status_code == 401
    assert (
        client.get("/api/documents/99999/download", headers=auth_headers(token_a)).status_code
        == 404
    )
