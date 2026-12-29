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
