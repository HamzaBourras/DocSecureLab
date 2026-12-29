"""Tests V1 confirmant les vulnérabilités intentionnelles LAB-01 à LAB-08.

Ces tests sont spécifiques à la version vulnérable de laboratoire
(``audit/v1-vulnerable``). Ils ne doivent pas être confondus avec les tests de
conformité de la future version sécurisée V2.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app
from tests.integration.helpers import (
    auth_headers,
    create_document,
    create_user_session,
    login,
    promote_to_admin,
    token_for,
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


def test_v1_lab03_vertical_privilege_escalation(client: TestClient) -> None:
    """LAB-03 : un USER accède aux routes admin et s'auto-promeut ADMIN."""
    user_a, token_a = create_user_session(client, "lab03.a@lab.test", "lab03_a")
    user_b, token_b = create_user_session(client, "lab03.b@lab.test", "lab03_b")
    user_a_id = int(user_a["id"])
    user_b_id = int(user_b["id"])

    # Accès aux données d'administration avec un jeton USER.
    users = client.get("/api/admin/users", headers=auth_headers(token_a))
    assert users.status_code == 200
    assert {item["email"] for item in users.json()} >= {"lab03.a@lab.test", "lab03.b@lab.test"}
    stats = client.get("/api/admin/stats", headers=auth_headers(token_a))
    assert stats.status_code == 200
    assert stats.json()["total_users"] >= 2

    # Auto-promotion USER -> ADMIN.
    promoted = client.patch(
        f"/api/admin/users/{user_a_id}/role",
        headers=auth_headers(token_a),
        json={"role": "ADMIN"},
    )
    assert promoted.status_code == 200
    assert promoted.json()["role"] == "ADMIN"

    # L'ancien jeton (rôle USER) est refusé par la cohérence de rôle conservée.
    assert client.get("/api/auth/me", headers=auth_headers(token_a)).status_code == 401
    new_token_a = token_for(client, "lab03.a@lab.test")
    me = client.get("/api/auth/me", headers=auth_headers(new_token_a))
    assert me.status_code == 200
    assert me.json()["role"] == "ADMIN"

    # Désactivation du compte d'un autre utilisateur par l'ancien USER devenu ADMIN.
    deactivated = client.patch(
        f"/api/admin/users/{user_b_id}/activation",
        headers=auth_headers(new_token_a),
        json={"is_active": False},
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["is_active"] is False
    assert client.get("/api/auth/me", headers=auth_headers(token_b)).status_code == 401
    assert login(client, "lab03.b@lab.test").status_code == 401

    # Auto-désactivation autorisée (garde-fou retiré).
    self_deactivate = client.patch(
        f"/api/admin/users/{user_a_id}/activation",
        headers=auth_headers(new_token_a),
        json={"is_active": False},
    )
    assert self_deactivate.status_code == 200
    assert self_deactivate.json()["is_active"] is False


def test_v1_lab04_sql_injection_search(client: TestClient) -> None:
    """LAB-04 : la concaténation SQL dans /search expose les documents d'autres comptes."""
    user_a, token_a = create_user_session(client, "lab04.a@lab.test", "lab04_a")
    _, token_b = create_user_session(client, "lab04.b@lab.test", "lab04_b")
    assert (
        create_document(
            client, token_a, title="Contrat lab04 alpha", description="Document de user.a"
        ).status_code
        == 201
    )
    assert (
        create_document(
            client,
            token_b,
            title="Rapport secret lab04",
            description="Document confidentiel de user.b",
        ).status_code
        == 201
    )

    legitimate = client.get(
        "/api/documents/search",
        params={"q": "Contrat lab04"},
        headers=auth_headers(token_a),
    )
    assert legitimate.status_code == 200
    legit_titles = [item["title"] for item in legitimate.json()]
    assert "Contrat lab04 alpha" in legit_titles
    assert "Rapport secret lab04" not in legit_titles

    injected = client.get(
        "/api/documents/search",
        params={"q": "' OR '1'='1"},
        headers=auth_headers(token_a),
    )
    assert injected.status_code == 200
    payload = injected.json()
    assert any(
        item["owner_id"] != user_a["id"] and item["title"] == "Rapport secret lab04"
        for item in payload
    ), payload


def test_v1_lab06_cors_misconfiguration(client: TestClient) -> None:
    """LAB-06 : toute origine est autorisée, y compris pour les méthodes d'écriture."""
    origin = "http://attaquant.local"

    preflight = client.options(
        "/api/documents",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "DELETE",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )
    assert preflight.status_code == 200
    allowed_origin = preflight.headers["access-control-allow-origin"]
    assert allowed_origin in {"*", origin}
    allowed_methods = preflight.headers["access-control-allow-methods"]
    assert "DELETE" in allowed_methods
    assert "PUT" in allowed_methods
    assert "authorization" in preflight.headers["access-control-allow-headers"].lower()

    _, token = create_user_session(client, "lab06@lab.test", "lab06_user")
    simple = client.get(
        "/api/documents",
        headers={"Origin": origin, **auth_headers(token)},
    )
    assert simple.status_code == 200
    assert simple.headers["access-control-allow-origin"] in {"*", origin}


def _forge_jwt(
    payload: dict[str, object],
    *,
    algorithm: str = "none",
    secret: str = "",
) -> str:
    return jwt.encode(payload, key=secret, algorithm=algorithm)


def test_v1_lab07_jwt_validation_bypass(client: TestClient) -> None:
    """LAB-07 : signature altérée, expiration et aud/iss erronés sont acceptés."""
    settings = get_settings()
    user, token = create_user_session(client, "lab07.a@lab.test", "lab07_a")
    user_id = str(user["id"])
    now = datetime.now(UTC)

    header, body, signature = token.split(".")
    tampered = f"{header}.{body}.{'A' * len(signature)}"
    assert client.get("/api/auth/me", headers=auth_headers(tampered)).status_code == 200

    base_payload: dict[str, object] = {
        "sub": user_id,
        "role": "USER",
        "jti": str(uuid.uuid4()),
        "iat": int((now - timedelta(hours=2)).timestamp()),
        "exp": int((now - timedelta(minutes=5)).timestamp()),
        "iss": "emetteur-inconnu",
        "aud": "audience-inconnue",
    }

    # Jeton expiré et avec iss/aud erronés, signé avec une clé arbitraire.
    forged_hs = _forge_jwt(base_payload, algorithm="HS256", secret="cle-arbitraire-non-secrete")
    assert client.get("/api/auth/me", headers=auth_headers(forged_hs)).status_code == 200

    # Jeton alg:none sans signature.
    forged_none = _forge_jwt(base_payload, algorithm="none")
    accepted = client.get("/api/auth/me", headers=auth_headers(forged_none))
    assert accepted.status_code == 200
    assert accepted.json()["email"] == "lab07.a@lab.test"
    assert settings.jwt_algorithm == "HS256"


def test_v1_lab07_forged_admin_alg_none(client: TestClient) -> None:
    """LAB-07 : un jeton alg:none usurpe le compte admin et accède à /api/admin."""
    admin, _ = create_user_session(client, "lab07.admin@lab.test", "lab07_admin")
    promote_to_admin("lab07.admin@lab.test")
    _ = token_for(client, "lab07.admin@lab.test")
    admin_id = str(admin["id"])
    now = datetime.now(UTC)

    forged_admin = _forge_jwt(
        {
            "sub": admin_id,
            "role": "ADMIN",
            "jti": str(uuid.uuid4()),
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=15)).timestamp()),
            "iss": "emetteur-inconnu",
            "aud": "audience-inconnue",
        },
        algorithm="none",
    )

    users = client.get("/api/admin/users", headers=auth_headers(forged_admin))
    assert users.status_code == 200
    assert "lab07.admin@lab.test" in {item["email"] for item in users.json()}

    stats = client.get("/api/admin/stats", headers=auth_headers(forged_admin))
    assert stats.status_code == 200
    assert stats.json()["total_users"] >= 1


def test_v1_lab08_actuator_and_verbose_errors(client: TestClient) -> None:
    """LAB-08 : endpoints /actuator exposés sans auth et erreurs 500 détaillées."""
    settings = get_settings()

    health = client.get("/actuator/health")
    assert health.status_code == 200
    assert health.json()["status"] == "UP"
    assert health.json()["components"]["db"]["details"]["host"] == "db:5432"

    metrics = client.get("/actuator/metrics")
    assert metrics.status_code == 200
    assert "db.connections.active" in metrics.json()["names"]

    env = client.get("/actuator/env")
    assert env.status_code == 200
    env_text = env.text
    assert "CHANGE_ME_LAB_ONLY" in env_text
    assert "lab-demo-password-only" in env_text
    # Aucune valeur réelle issue de .env / settings n'est exposée.
    assert settings.jwt_secret not in env_text
    assert settings.database_url not in env_text

    _, token = create_user_session(client, "lab08@lab.test", "lab08_user")
    with TestClient(app, raise_server_exceptions=False) as safe_client:
        verbose = safe_client.get("/api/documents/abc", headers=auth_headers(token))
    assert verbose.status_code == 500
    body = verbose.json()
    assert body["exception"] == "ValueError"
    assert "invalid literal for int()" in body["message"]
    assert "Traceback (most recent call last)" in body["traceback"]
    assert body["path"] == "/api/documents/abc"
    assert body["request_id"]
