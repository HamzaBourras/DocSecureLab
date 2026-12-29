"""Tests V1 confirmant les vulnérabilités intentionnelles LAB-01 à LAB-08.

Ces tests sont spécifiques à la version vulnérable de laboratoire
(``audit/v1-vulnerable``). Ils ne doivent pas être confondus avec les tests de
conformité de la future version sécurisée V2.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from tests.integration.helpers import (
    auth_headers,
    create_document,
    create_user_session,
    update_document,
)

pytestmark = pytest.mark.v1_lab


def test_v1_lab01_idor_read(client: TestClient) -> None:
    """LAB-01 : user.a lit les métadonnées d'un document appartenant à user.b."""
    _, token_a = create_user_session(client, "lab01.a@lab.test", "lab01_a")
    _, token_b = create_user_session(client, "lab01.b@lab.test", "lab01_b")
    created = create_document(
        client,
        token_b,
        title="Secret de user.b",
        description="Contenu confidentiel fictif de user.b",
    )
    assert created.status_code == 201
    doc_b = created.json()

    # La liste de user.a ne contient pas le document de user.b (filtrage conservé).
    listed_a = client.get("/api/documents", headers=auth_headers(token_a))
    assert listed_a.status_code == 200
    assert doc_b["id"] not in [item["id"] for item in listed_a.json()]

    # Vulnérabilité LAB-01 : lecture directe par identifiant sans contrôle de propriété.
    idor = client.get(f"/api/documents/{doc_b['id']}", headers=auth_headers(token_a))
    assert idor.status_code == 200
    leaked = idor.json()
    assert leaked["id"] == doc_b["id"]
    assert leaked["title"] == "Secret de user.b"
    assert leaked["description"] == "Contenu confidentiel fictif de user.b"
    assert leaked["owner_id"] == doc_b["owner_id"]

    # Le téléchargement reste protégé (hors périmètre de LAB-01).
    download = client.get(f"/api/documents/{doc_b['id']}/download", headers=auth_headers(token_a))
    assert download.status_code == 403


def test_v1_lab02_horizontal_write_and_delete(client: TestClient) -> None:
    """LAB-02 : user.a modifie puis supprime les documents de user.b."""
    _, token_a = create_user_session(client, "lab02.a@lab.test", "lab02_a")
    _, token_b = create_user_session(client, "lab02.b@lab.test", "lab02_b")
    doc_to_update = create_document(
        client,
        token_b,
        title="Document B à modifier",
        description="Description initiale de user.b",
    ).json()
    doc_to_delete = create_document(
        client,
        token_b,
        title="Document B à supprimer",
        description="Document fictif destiné au test de suppression croisée",
    ).json()

    updated = update_document(
        client,
        token_a,
        int(doc_to_update["id"]),
        data={"title": "Document B altéré par user.a", "description": "Contenu modifié"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Document B altéré par user.a"
    assert updated.json()["description"] == "Contenu modifié"
    assert updated.json()["owner_id"] == doc_to_update["owner_id"]

    # user.b constate l'altération de son document.
    viewed_by_owner = client.get(
        f"/api/documents/{doc_to_update['id']}", headers=auth_headers(token_b)
    )
    assert viewed_by_owner.status_code == 200
    assert viewed_by_owner.json()["title"] == "Document B altéré par user.a"

    deleted = client.delete(f"/api/documents/{doc_to_delete['id']}", headers=auth_headers(token_a))
    assert deleted.status_code == 204
    gone = client.get(f"/api/documents/{doc_to_delete['id']}", headers=auth_headers(token_b))
    assert gone.status_code == 404
