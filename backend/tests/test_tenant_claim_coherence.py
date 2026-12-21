"""Fase 8.2: the signed tenant claim is authoritative over header/subdomain."""

ME_URL = "/api/v1/auth/me"


def test_coherent_tenant_header_is_allowed(client, auth_headers):
    assert client.get(ME_URL, headers=auth_headers).status_code == 200


def test_incoherent_tenant_header_is_rejected(client, auth_headers):
    headers = dict(auth_headers, **{"X-Tenant-ID": "2"})
    response = client.get(ME_URL, headers=headers)
    assert response.status_code == 403


def test_tenant_is_resolved_from_claim_without_header(client, auth_headers):
    headers = {"Authorization": auth_headers["Authorization"]}
    response = client.get(ME_URL, headers=headers)
    assert response.status_code == 200
    assert response.headers["X-Tenant-ID"] == "1"
