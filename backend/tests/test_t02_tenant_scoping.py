"""T0.2: ORM-level tenant scoping with a fail-closed contextvars tenant context.

Acceptance criteria from docs/ERPSEED_REFACTORING_PLAN.md (T0.2):
- read, get by id, lazy relationship, update, delete are scoped to the active tenant;
- inserting a record with another tenant's tenant_id is rejected;
- without a tenant context, tenant-scoped access fails closed;
- explicit, tracked bypass is available via ``system_context(reason=...)``.
"""
from datetime import UTC, datetime

import pytest

from backend.core.models import Tenant, TenantMember
from backend.core.services.tenant import (
    TenantContext,
    TenantContextError,
    get_system_context_reason,
    system_context,
)
from backend.extensions import db
from backend.modules.products.infrastructure.models import Product
from backend.modules.users.infrastructure.models import User


@pytest.fixture
def two_tenants(app):
    """Create two tenants with distinct products and tenant members."""
    with system_context(reason="test_setup"):
        t1 = Tenant(name="Tenant 1", slug="t02-one", is_active=True)
        t2 = Tenant(name="Tenant 2", slug="t02-two", is_active=True)
        db.session.add_all([t1, t2])
        db.session.flush()

        u1 = User(tenant_id=t1.id, email="u1@t02.test", role="admin", is_active=True)
        u2 = User(tenant_id=t2.id, email="u2@t02.test", role="admin", is_active=True)
        db.session.add_all([u1, u2])
        db.session.flush()

        p1 = Product(tenant_id=t1.id, name="Product One", code="P1")
        p2 = Product(tenant_id=t2.id, name="Product Two", code="P2")
        p1_deleted = Product(
            tenant_id=t1.id, name="Deleted One", code="P1-DEL",
            deleted_at=datetime.now(UTC),
        )
        db.session.add_all([p1, p2, p1_deleted])
        db.session.flush()

        m1 = TenantMember(tenant_id=t1.id, userId=u1.id, ruolo="admin")
        m2 = TenantMember(tenant_id=t2.id, userId=u2.id, ruolo="admin")
        db.session.add_all([m1, m2])
        db.session.commit()

        ids = {
            "t1": t1.id, "t2": t2.id,
            "p1": p1.id, "p2": p2.id, "p1_deleted": p1_deleted.id,
            "m1": m1.id, "m2": m2.id,
        }
    db.session.expunge_all()
    return ids


def test_scoping_read_get_lazy_relationship_update_delete_and_insert(app, two_tenants):
    TenantContext.set_tenant(two_tenants["t1"])

    # Legacy Query, select(), and soft delete
    found = Product.query.all()
    assert [p.id for p in found] == [two_tenants["p1"]]
    assert two_tenants["p2"] not in [p.id for p in found]
    assert two_tenants["p1_deleted"] not in [p.id for p in found]
    assert Product.query.get(two_tenants["p2"]) is None
    assert db.session.get(Product, two_tenants["p2"]) is None
    assert db.session.get(Product, two_tenants["p1_deleted"]) is None

    # Lazy relationship load is scoped too
    tenant1 = db.session.get(Tenant, two_tenants["t1"])
    assert [m.id for m in tenant1.members.all()] == [two_tenants["m1"]]

    # Bulk update and delete cannot touch other tenant's rows
    updated = Product.query.filter_by(id=two_tenants["p2"]).update({"name": "hacked"})
    assert updated == 0
    deleted = Product.query.filter_by(id=two_tenants["p2"]).delete()
    assert deleted == 0

    # before_flush rejects inserting a record for another tenant
    with pytest.raises(TenantContextError):
        db.session.add(Product(tenant_id=two_tenants["t2"], name="Intruder", code="X"))
        db.session.commit()
    db.session.rollback()

    with system_context(reason="test_verify"):
        assert db.session.get(Product, two_tenants["p2"]).name == "Product Two"


def test_before_flush_assigns_active_tenant_id(app, two_tenants):
    TenantContext.set_tenant(two_tenants["t1"])
    product = Product(name="Created In Context", code="P1-NEW")
    db.session.add(product)
    db.session.commit()
    assert product.tenant_id == two_tenants["t1"]


def test_fail_closed_without_tenant_context(app, two_tenants):
    assert TenantContext.get_tenant_id() is None
    with pytest.raises(TenantContextError):
        Product.query.all()
    with pytest.raises(TenantContextError):
        db.session.get(Product, two_tenants["p1"])
    with pytest.raises(TenantContextError):
        db.session.add(Product(name="Orphan", code="ORPHAN"))
        db.session.commit()
    db.session.rollback()


def test_system_context_is_explicit_and_tracked(app, two_tenants):
    with pytest.raises(ValueError):
        with system_context(reason=""):
            pass

    assert get_system_context_reason() is None
    with system_context(reason="login"):
        assert get_system_context_reason() == "login"
        assert len(Product.query.all()) == 2  # excludes soft-deleted row
    assert get_system_context_reason() is None
    with pytest.raises(TenantContextError):
        Product.query.all()
