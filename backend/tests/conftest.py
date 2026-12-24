"""Shared fixtures for backend tests.

Configures Flask app with in-memory SQLite, registers auth user,
and initializes DI container services for CQRS-based modules.
"""
import os

import pytest
from sqlalchemy import text

from backend import create_app
from backend.core.container import get_container
from backend.extensions import db


def _register_module_services():
    """Register all CQRS module services in the DI container."""
    container = get_container()
    from backend.modules.invoicing.container import register as register_invoicing
    from backend.modules.tax.container import register as register_tax
    register_tax(container)
    register_invoicing(container)


def _reset_postgres_schema():
    if db.engine.dialect.name != "postgresql":
        return
    with db.engine.begin() as connection:
        connection.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))


@pytest.fixture
def app():
    os.environ["JWT_SECRET_KEY"] = "test-secret-key-very-long-and-secure-enough"
    database_url = os.getenv("DATABASE_URL", "sqlite:///:memory:")
    app = create_app(database_url)
    app.config.update({
        "TESTING": True,
        "JWT_SECRET_KEY": "test-secret-key-very-long-and-secure-enough",
        "SQLALCHEMY_DATABASE_URI": database_url,
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "CACHE_TYPE": "NullCache",
    })

    from backend.core.services.tenant import TenantContext
    TenantContext.clear()

    with app.app_context():
        _reset_postgres_schema()
        db.create_all()
        _register_module_services()
        yield app
        db.session.remove()
        TenantContext.clear()
        if db.engine.dialect.name != "postgresql":
            db.drop_all()
    from backend.app.plugin_registry import PluginRegistry
    PluginRegistry._plugins = {}
    PluginRegistry._enabled_plugins = []
    from backend.shared.events.event_bus import reset_event_bus
    reset_event_bus()
    from backend.extensions import cache
    cache.clear()
    # Clear cache after each test to prevent interference


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth_headers(client):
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
    token = data["access_token"]
    return {"Authorization": f"Bearer {token}", "X-Tenant-ID": "1"}
