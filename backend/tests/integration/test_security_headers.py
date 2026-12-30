"""Tests d'intégration des en-têtes de sécurité et de la politique CORS."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.config import get_settings
from tests.integration.helpers import auth_headers, create_user_session


def test_health_and_api_security_headers(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "no-referrer"
    assert (
        response.headers["content-security-policy"] == "default-src 'none'; frame-ancestors 'none'"
    )
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["x-request-id"]


def test_technical_endpoints_are_not_public_and_errors_are_generic(client: TestClient) -> None:
    """V2 : les endpoints techniques sont absents et les erreurs n'exposent pas de trace."""
    actuator = client.get("/actuator/env")
    assert actuator.status_code == 404

    invalid_id = client.get(
        "/api/documents/not-an-integer",
        headers={"Authorization": "Bearer invalid-test-token"},
    )
    assert invalid_id.status_code == 401

    # La validation typée doit répondre 422 après authentification, sans erreur interne.
    _, token = create_user_session(client, "errors@lab.test", "errors_user")
    invalid_id = client.get(
        "/api/documents/not-an-integer",
        headers=auth_headers(token),
    )
    assert invalid_id.status_code == 422
    assert "traceback" not in invalid_id.json()
    assert "exception" not in invalid_id.json()


def test_cors_allows_only_configured_origins(client: TestClient) -> None:
    """V2 : seule la liste blanche CORS est acceptée."""
    settings = get_settings()
    allowed_origin = settings.cors_origins_list[0]

    preflight = client.options(
        "/api/auth/login",
        headers={
            "Origin": allowed_origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers["access-control-allow-origin"] == allowed_origin
    assert "access-control-allow-credentials" not in preflight.headers

    attacker_preflight = client.options(
        "/api/auth/login",
        headers={
            "Origin": "https://attaquant.example",
            "Access-Control-Request-Method": "DELETE",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )
    assert attacker_preflight.status_code == 400
    assert "access-control-allow-origin" not in attacker_preflight.headers

    simple = client.get(
        "/api/documents",
        headers={"Origin": "https://attaquant.example"},
    )
    assert simple.status_code == 401
    assert "access-control-allow-origin" not in simple.headers
