"""Seed initial data using ModuleRecord."""

from backend.core.models import ModuleRecord, Tenant, db
from backend.modules.users.infrastructure.models import User
from backend.core.models.tenant_module_record import TenantModuleRecord


def seed_modules():
    """Seed default module records."""
    # Core module
    core = ModuleRecord.create(
        name="core",
        title="Core Module",
        description="Core ERPSeed module",
        module_type="system",
        is_core=True,
        status="published",
        category="core",
        is_free=True,
        version="1.0.0",
    )
    db.session.add(core)

    # Standard modules
    standard_modules = [
        ("sales", "Sales Module", "Sales and CRM module"),
        ("purchases", "Purchases Module", "Purchases and Procurement module"),
        ("inventory", "Inventory Module", "Warehouse and inventory management"),
        ("accounting", "Accounting Module", "Accounting and finance"),
        ("invoicing", "Invoicing Module", "Invoicing and billing"),
        ("products", "Products Module", "Product catalog and management"),
        ("users", "Users Module", "User management and authentication"),
    ]

    for name, title, description in standard_modules:
        mod = ModuleRecord.create(
            name=name,
            title=title,
            description=description,
            module_type="custom",
            is_core=False,
            status="published",
            category="builtin",
        )
        db.session.add(mod)

    db.session.commit()


def seed_tenant_modules():
    """Seed default tenant module activations."""
    # Get the core module
    core = ModuleRecord.query.filter_by(name="core").first()
    if not core:
        return

    # Get all tenants
    tenants = Tenant.query.all()

    for tenant in tenants:
        # Enable core module for all tenants
        TenantModuleRecord.enable_for_tenant(core, tenant.id)

    db.session.commit()


def main():
    """Run all seeding."""
    seed_modules()
    seed_tenant_modules()
    print("Modules and tenant modules seeded successfully.")


if __name__ == "__main__":
    main()
