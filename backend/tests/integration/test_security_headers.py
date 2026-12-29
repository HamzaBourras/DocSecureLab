"""Tests d'intégration des en-têtes de sécurité et de la politique CORS."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.config import get_settings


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


def test_cors_allows_only_configured_origins(client: TestClient) -> None:
    """V1 LAB-06 : la liste blanche est remplacée par un wildcard permissif."""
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
    assert preflight.headers["access-control-allow-origin"] in {"*", allowed_origin}
    assert "access-control-allow-credentials" not in preflight.headers

    # V1 LAB-06 : une origine inconnue est désormais acceptée par le préflight.
    attacker_preflight = client.options(
        "/api/auth/login",
        headers={
            "Origin": "https://attaquant.example",
            "Access-Control-Request-Method": "DELETE",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )
    assert attacker_preflight.status_code == 200
    assert attacker_preflight.headers["access-control-allow-origin"] in {
        "*",
        "https://attaquant.example",
    }
    assert "DELETE" in attacker_preflight.headers["access-control-allow-methods"]

    simple = client.get(
        "/api/documents",
        headers={"Origin": "https://attaquant.example"},
    )
    assert simple.status_code == 401
    assert simple.headers["access-control-allow-origin"] in {"*", "https://attaquant.example"}
