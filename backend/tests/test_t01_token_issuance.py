"""T0.1: no token is issued without verified credentials and tenant claim.

Acceptance criteria from docs/ERPSEED_REFACTORING_PLAN.md (T0.1):
- no token is emitted without a valid password;
- an authenticated request whose JWT has no ``tenant_id`` claim cannot select
  a tenant via ``X-Tenant-ID`` or read tenant data;
- the ``X-Tenant-ID`` header is honoured only on declared public endpoints.
"""
import pytest
from flask_jwt_extended import create_access_token

from backend.core.services import AuthService
from backend.extensions import db
from backend.modules.users.infrastructure.models import User

REG_DATA = {
    "email": "admin@t01.test",
    "password": "Password123!",
    "first_name": "Test",
    "last_name": "Admin",
    "tenant_name": "T01 Tenant",
    "tenant_slug": "t01-tenant",
}


def _register(client):
    response = client.post("/api/v1/auth/register", json=REG_DATA)
    assert response.status_code == 201
    return response.get_json()


def test_no_token_is_emitted_without_valid_password(client):
    """A wrong password must never produce tokens; removed MFA routes must not either."""
    _register(client)

    response = client.post(
        "/api/v1/auth/login",
        json={"email": REG_DATA["email"], "password": "WrongPassword!"},
    )
    assert response.status_code == 401
    body = response.get_json() or {}
    assert "access_token" not in body
    assert "refresh_token" not in body

    with pytest.raises(ValueError):
        AuthService.login(REG_DATA["email"], "WrongPassword!")

    for path, payload in (
        ("/api/v1/auth/mfa/challenge", {"email": REG_DATA["email"]}),
        ("/api/v1/auth/mfa/verify", {"challenge_id": "x", "token": "123456"}),
    ):
        bypass = client.post(path, json=payload)
        assert bypass.status_code == 404
        assert "access_token" not in (bypass.get_json() or {})


def test_claimless_token_cannot_select_tenant_or_read_tenant_data(client):
    """A signed token without tenant_id must receive 403 even with a valid header."""
    data = _register(client)
    token = create_access_token(
        identity=str(data["user"]["id"]),
        additional_claims={"role": "admin", "email": REG_DATA["email"]},
    )
    headers = {"Authorization": f"Bearer {token}", "X-Tenant-ID": "1"}

    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 403
    assert "X-Tenant-ID" not in me.headers
    assert "X-Tenant-Slug" not in me.headers
    assert REG_DATA["email"] not in me.get_data(as_text=True)

    products = client.get("/api/v1/products", headers=headers)
    assert products.status_code == 403
    assert "X-Tenant-ID" not in products.headers


def test_auth_service_refuses_to_issue_token_without_tenant(app, client):
    """A user with no tenant must not receive a claim-less access token."""
    with app.app_context():
        orphan = User(email="orphan@t01.test", role="admin", is_active=True)
        orphan.set_password(REG_DATA["password"])
        db.session.add(orphan)
        db.session.commit()

    with pytest.raises(ValueError):
        AuthService.login("orphan@t01.test", REG_DATA["password"])

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "orphan@t01.test", "password": REG_DATA["password"]},
    )
    assert response.status_code == 401
    assert "access_token" not in (response.get_json() or {})


def test_header_is_ignored_on_undeclared_public_endpoints(client):
    """X-Tenant-ID is honoured only for explicitly declared public endpoints."""
    protected = client.get("/api/v1/auth/me", headers={"X-Tenant-ID": "1"})
    assert protected.status_code == 401
    assert "X-Tenant-ID" not in protected.headers

    preview = client.post(
        "/api/v1/documents/preview-totals",
        json={"lines": [{"quantity": 1, "unit_price": 10}]},
        headers={"X-Tenant-ID": "1"},
    )
    assert preview.status_code == 200
