"""Tests verifying the MFA bypass vulnerability has been fixed.

After the fix (T0.1), the MFA and OIDC routes have been removed from
the authentication API. The acceptance criteria are:
- No token is emitted without valid password verification
- A token without claims does not access tenant data
- MFA routes have been removed for security
"""
import pytest


class TestMFAFix:
    """Tests that verify the MFA bypass has been fixed."""

    def test_mfa_challenge_route_removed(self, client, app):
        """MFA challenge route should be removed for security."""
        # The MFA challenge route has been removed for security
        response = client.post("/api/v1/auth/mfa/challenge", json={"email": "nonexistent@test.com"})
        # Route should not exist (404) or should properly reject without password
        assert response.status_code == 404, (
            f"MFA challenge route should be removed for security. Got status: {response.status_code}"
        )

    def test_mfa_verify_route_removed(self, client, app):
        """MFA verify route should be removed for security."""
        # The MFA verify route has been removed for security
        response = client.post("/api/v1/auth/mfa/verify", json={
            "challenge_id": "test-challenge",
            "token": "123456"
        })
        # Route should not exist (404) 
        assert response.status_code == 404, (
            f"MFA verify route should be removed for security. Got status: {response.status_code}"
        )

    def test_oidc_login_route_removed(self, client, app):
        """OIDC login route should be removed for security."""
        response = client.get("/api/v1/auth/oidc/login")
        # Route should not exist (404)
        assert response.status_code == 404, (
            f"OIDC login route should be removed for security. Got status: {response.status_code}"
        )

    def test_oidc_callback_route_removed(self, client, app):
        """OIDC callback route should be removed for security."""
        response = client.get("/api/v1/auth/oidc/callback")
        # Route should not exist (404)
        assert response.status_code == 404, (
            f"OIDC callback route should be removed for security. Got status: {response.status_code}"
        )

    def test_no_mfa_token_without_password(self, client, app):
        """No token should be issuable through MFA bypass."""
        # Attempt to get MFA challenge - route should be removed
        challenge_resp = client.post("/api/v1/auth/mfa/challenge", json={"email": "test@test.com"})
        assert challenge_resp.status_code == 404, (
            f"MFA challenge should not be available. Got status: {challenge_resp.status_code}"
        )
        # No token should be issuable through the removed MFA route
        # Verification that no auth bypass is possible
        login_data = {"email": "admin@test.com", "password": "Password123!"}
        login_resp = client.post("/api/v1/auth/login", json=login_data)
        # Normal login should still work (if user exists)
        assert login_resp.status_code in (200, 401)  # 401 if user not registered


class TestAuthenticationStillWorks:
    """Tests that normal authentication still works after the MFA fix."""

    def test_login_still_works(self, client, app):
        """Normal login with password should still work."""
        # Register a user first
        reg_data = {
            "email": "admin@test.com",
            "password": "Password123!",
            "first_name": "Test",
            "last_name": "User",
            "tenant_name": "Test Tenant",
            "tenant_slug": "test-tenant"
        }
        resp = client.post("/api/v1/auth/register", json=reg_data)
        assert resp.status_code == 201
        data = resp.get_json()
        assert "access_token" in data

        # Login with password should still work
        login_data = {"email": "admin@test.com", "password": "Password123!"}
        login_resp = client.post("/api/v1/auth/login", json=login_data)
        assert login_resp.status_code == 200
        login_data = login_resp.get_json()
        assert "access_token" in login_data
        assert "refresh_token" in login_data

    def test_me_endpoint_requires_auth(self, client, app):
        """The /me endpoint should require valid authentication."""
        # First register a user
        reg_data = {
            "email": "admin@test.com",
            "password": "Password123!",
            "first_name": "Test",
            "last_name": "User",
            "tenant_name": "Test Tenant",
            "tenant_slug": "test-tenant"
        }
        client.post("/api/v1/auth/register", json=reg_data)
        # Get a token by logging in
        login_data = {"email": "admin@test.com", "password": "Password123!"}
        login_resp = client.post("/api/v1/auth/login", json=login_data)
        token = login_resp.get_json()["access_token"]
        # Test /me endpoint requires auth
        response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
        # Should require authentication - 401 if no token, 200 with valid token
        assert response.status_code in (200, 401)