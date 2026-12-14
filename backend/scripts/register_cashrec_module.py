"""Register cashrec module using ModuleRecord."""
from backend.core.models.module_record import ModuleRecord


def register_cashrec_module():
    """Register the cashrec module in the system."""
    # Check if already registered
    existing = ModuleRecord.get_module_by_id("cashrec")
    if existing:
        return existing

    # Create the cashrec module
    module = ModuleRecord.create(
        name="cashrec",
        title="Cash Recognizer",
        description="Module for cash recognition and processing",
        module_type="custom",
        is_core=False,
        status="published",
        category="builtin",
        price=0.0,
    )

    db.session.add(module)
    db.session.commit()

    # Enable for all tenants
    tenants = Tenant.query.all()
    for tenant in tenants:
        ModuleRecord.enable_for_tenant(module, tenant.id)

    db.session.commit()
    return module


if __name__ == "__main__":
    register_cashrec_module()
    print("Cashrec module registered successfully.")
