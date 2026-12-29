"""Tests d'intégration des routes d'administration et des rôles."""

from __future__ import annotations

from fastapi.testclient import TestClient

from tests.integration.helpers import (
    DEFAULT_PASSWORD,
    auth_headers,
    create_document,
    create_user_session,
    login,
    promote_to_admin,
    register,
    token_for,
)


def _setup_admin(client: TestClient) -> str:
    create_user_session(client, "admin@lab.test", "admin_test")
    promote_to_admin("admin@lab.test")
    return token_for(client, "admin@lab.test")


def test_admin_routes_v1_require_authentication_only(client: TestClient) -> None:
    """V1 LAB-03 : l'anonyme reste refusé (401) mais un USER accède aux routes admin."""
    _, token_user = create_user_session(client, "user@lab.test", "user_test")
    token_admin = _setup_admin(client)

    routes = [
        ("get", "/api/admin/users", None),
        ("get", "/api/admin/stats", None),
        ("patch", "/api/admin/users/999/role", {"role": "ADMIN"}),
        ("patch", "/api/admin/users/999/activation", {"is_active": False}),
    ]
    for method, path, body in routes:
        request_kwargs = {"json": body} if body is not None else {}
        anonymous = getattr(client, method)(path, **request_kwargs)
        assert anonymous.status_code == 401, (method, path, anonymous.text)
        # V1 LAB-03 : un USER authentifié n'est plus bloqué par un 403.
        user_call = getattr(client, method)(
            path, headers=auth_headers(token_user), **request_kwargs
        )
        expected = 200 if method == "get" else 404
        assert user_call.status_code == expected, (method, path, user_call.text)

    assert client.get("/api/admin/users", headers=auth_headers(token_admin)).status_code == 200
    assert client.get("/api/admin/stats", headers=auth_headers(token_admin)).status_code == 200


def test_admin_can_list_users_and_change_role(client: TestClient) -> None:
    token_admin = _setup_admin(client)
    user, old_token = create_user_session(client, "target@lab.test", "target_user")
    target_id = int(user["id"])

    listing = client.get("/api/admin/users", headers=auth_headers(token_admin))
    assert listing.status_code == 200
    users = listing.json()
    assert len(users) == 2
    assert all("hashed_password" not in item for item in users)
    assert all("password" not in item for item in users)

    promoted = client.patch(
        f"/api/admin/users/{target_id}/role",
        headers=auth_headers(token_admin),
        json={"role": "ADMIN"},
    )
    assert promoted.status_code == 200
    assert promoted.json()["role"] == "ADMIN"

    # Le jeton émis avant le changement de rôle n'est plus accepté.
    assert client.get("/api/admin/users", headers=auth_headers(old_token)).status_code == 401
    new_admin_token = token_for(client, "target@lab.test")
    assert client.get("/api/admin/users", headers=auth_headers(new_admin_token)).status_code == 200

    demoted = client.patch(
        f"/api/admin/users/{target_id}/role",
        headers=auth_headers(token_admin),
        json={"role": "USER"},
    )
    assert demoted.status_code == 200
    assert demoted.json()["role"] == "USER"

    invalid = client.patch(
        f"/api/admin/users/{target_id}/role",
        headers=auth_headers(token_admin),
        json={"role": "SUPERADMIN"},
    )
    assert invalid.status_code == 422
    extra = client.patch(
        f"/api/admin/users/{target_id}/role",
        headers=auth_headers(token_admin),
        json={"role": "USER", "is_active": False},
    )
    assert extra.status_code == 422
    missing = client.patch(
        "/api/admin/users/99999/role",
        headers=auth_headers(token_admin),
        json={"role": "ADMIN"},
    )
    assert missing.status_code == 404


def test_admin_activation_flow_and_self_protections(client: TestClient) -> None:
    token_admin = _setup_admin(client)
    user_b, token_b = create_user_session(client, "user.b@lab.test", "user_b_test")
    user_b_id = int(user_b["id"])
    admin_me = client.get("/api/auth/me", headers=auth_headers(token_admin)).json()
    admin_id = int(admin_me["id"])

    # V1 LAB-03 : les garde-fous d'auto-modification (400) sont retirés ; l'escalade
    # verticale et l'auto-désactivation sont couvertes par test_v1_lab03.

    deactivated = client.patch(
        f"/api/admin/users/{user_b_id}/activation",
        headers=auth_headers(token_admin),
        json={"is_active": False},
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["is_active"] is False

    # Un compte désactivé ne peut plus utiliser son jeton ni se reconnecter.
    assert client.get("/api/auth/me", headers=auth_headers(token_b)).status_code == 401
    failed_login = login(client, "user.b@lab.test", DEFAULT_PASSWORD)
    assert failed_login.status_code == 401
    assert failed_login.json()["detail"] == "Email ou mot de passe incorrect."

    reactivated = client.patch(
        f"/api/admin/users/{user_b_id}/activation",
        headers=auth_headers(token_admin),
        json={"is_active": True},
    )
    assert reactivated.status_code == 200
    assert reactivated.json()["is_active"] is True
    assert client.get("/api/auth/me", headers=auth_headers(token_b)).status_code == 200

    missing = client.patch(
        "/api/admin/users/99999/activation",
        headers=auth_headers(token_admin),
        json={"is_active": False},
    )
    assert missing.status_code == 404

    # V1 LAB-03 : un administrateur peut désormais désactiver son propre compte.
    self_deactivate = client.patch(
        f"/api/admin/users/{admin_id}/activation",
        headers=auth_headers(token_admin),
        json={"is_active": False},
    )
    assert self_deactivate.status_code == 200
    assert self_deactivate.json()["is_active"] is False
    assert client.get("/api/auth/me", headers=auth_headers(token_admin)).status_code == 401


def test_admin_stats_reflect_database(client: TestClient) -> None:
    token_admin = _setup_admin(client)
    user_b, token_b = create_user_session(client, "stats.b@lab.test", "stats_b")
    create_user_session(client, "stats.c@lab.test", "stats_c")
    assert create_document(client, token_admin, title="Doc admin").status_code == 201
    assert create_document(client, token_b, title="Doc B").status_code == 201

    stats = client.get("/api/admin/stats", headers=auth_headers(token_admin))
    assert stats.status_code == 200
    body = stats.json()
    assert body == {
        "total_users": 3,
        "active_users": 3,
        "admin_users": 1,
        "total_documents": 2,
    }

    client.patch(
        f"/api/admin/users/{user_b['id']}/activation",
        headers=auth_headers(token_admin),
        json={"is_active": False},
    )
    updated = client.get("/api/admin/stats", headers=auth_headers(token_admin)).json()
    assert updated["active_users"] == 2
    assert updated["total_users"] == 3


def test_registration_never_allows_role_escalation(client: TestClient) -> None:
    response = register(client, "simple@lab.test", "simple_user")
    assert response.status_code == 201
    assert response.json()["role"] == "USER"
    token = token_for(client, "simple@lab.test")
    # V1 LAB-03 : l'inscription crée toujours un USER, mais un USER accède aux routes admin.
    assert client.get("/api/admin/users", headers=auth_headers(token)).status_code == 200
