"""
Import/Export module with ModuleRecord support.
"""
from typing import Any

from backend.core.models.module_record import ModuleRecord
from backend.extensions import db


def export_modules() -> list[dict[str, Any]]:
    """Export all module records."""
    modules = ModuleRecord.query.all()
    return [m.to_dict() for m in modules]


def import_modules(module_data: list[dict[str, Any]]) -> list[ModuleRecord]:
    """Import module records."""
    imported = []
    for data in module_data:
        # Check if module already exists
        existing = ModuleRecord.query.filter_by(name=data.get("name")).first()
        if existing:
            # Update existing
            for key, value in data.items():
                if hasattr(existing, key) and key not in ("id", "created_at", "updated_at"):
                    setattr(existing, key, value)
            imported.append(existing)
        else:
            # Create new
            module = ModuleRecord.create(**data)
            db.session.add(module)
            db.session.flush()
            imported.append(module)
    db.session.commit()
    return imported


def get_module_by_name(name: str) -> ModuleRecord | None:
    """Get a module record by name."""
    return ModuleRecord.query.filter_by(name=name).first()


def get_enabled_modules_for_tenant(tenant_id: int) -> list[ModuleRecord]:
    """Get modules enabled for a specific tenant."""
    return ModuleRecord.get_enabled_for_tenant(tenant_id)


def check_module_ownership(module_id: str, tenant_id: int) -> bool:
    """Check if a module is enabled for a tenant."""
    module = ModuleRecord.get_module_by_id(module_id)
    if not module:
        return False

    # Core modules are always available
    if module.is_core:
        return True

    # Check tenant enablement
    enabled = ModuleRecord.get_enabled_for_tenant(tenant_id)
    return module in enabled


def get_available_modules() -> list[ModuleRecord]:
    """Get all available (published, non-core) modules."""
    return ModuleRecord.get_available_modules()
