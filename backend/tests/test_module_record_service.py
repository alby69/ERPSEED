"""Regression tests for the unified ModuleRecord consolidation (Fase 7.2)."""

import pytest

from backend.core.models import ModuleRecord, Tenant
from backend.core.models.tenant_module_record import TenantModuleRecord
from backend.core.services.module_service import (
    ModuleNotFoundError,
    ModuleService,
    PlanNotCompatibleError,
)
from backend.core.services.tenant_module_service import TenantModuleService
from backend.extensions import db


@pytest.fixture
def tenant():
    tenant = Tenant(name="Acme", slug="acme", plan="professional")
    db.session.add(tenant)
    db.session.commit()
    return tenant


@pytest.fixture
def module():
    module = ModuleRecord.create(
        name="crm",
        title="CRM",
        status="published",
        category="builtin",
        is_core=False,
    )
    db.session.add(module)
    db.session.commit()
    return module


def test_module_record_replaces_legacy_models(app, module):
    assert ModuleRecord.__tablename__ == "modules"
    assert ModuleService.get_module_by_id("crm") is module
    assert ModuleRecord.module_exists("crm")
    assert not ModuleRecord.module_is_core("crm")
    assert ModuleRecord.module_is_published("crm")
    assert module.to_dict()["name"] == "crm"


def test_tenant_module_enable_disable_and_config(app, tenant, module):
    activation = TenantModuleService.enable_module(
        tenant.id, "crm", license_key="license-123", config={"theme": "dark"}
    )
    assert isinstance(activation, TenantModuleRecord)
    assert activation.is_enabled is True
    assert TenantModuleService.is_module_enabled(tenant.id, "crm")
    assert TenantModuleService.get_module_config(tenant.id, "crm") == {"theme": "dark"}

    TenantModuleService.update_module_config(tenant.id, "crm", {"lang": "it"})
    assert TenantModuleService.get_module_config(tenant.id, "crm") == {
        "theme": "dark",
        "lang": "it",
    }

    assert TenantModuleService.disable_module(tenant.id, "crm") is True
    assert not TenantModuleService.is_module_enabled(tenant.id, "crm")


def test_enable_module_checks_plan(app, tenant, module):
    module.plan_required = "enterprise"
    db.session.commit()
    with pytest.raises(PlanNotCompatibleError):
        TenantModuleService.enable_module(tenant.id, "crm")


def test_enable_unknown_module_raises(app, tenant):
    with pytest.raises(ModuleNotFoundError):
        TenantModuleService.enable_module(tenant.id, "missing")
