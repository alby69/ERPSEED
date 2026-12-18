"""Custom modules API using ModuleRecord."""

from flask import Blueprint
from backend.core.models.module_record import ModuleRecord

blp = Blueprint('custom_modules', __name__, url_prefix='/api/v1/custom-modules')


def get_user_modules(tenant_id: int) -> list[ModuleRecord]:
    """Get modules for a specific user/tenant."""
    return ModuleRecord.get_enabled_for_tenant(tenant_id)


def get_all_modules() -> list[ModuleRecord]:
    """Get all available modules."""
    return ModuleRecord.get_available_modules()


def get_core_modules() -> list[ModuleRecord]:
    """Get all core modules."""
    return ModuleRecord.get_core_modules()


def get_module(module_id: str) -> ModuleRecord | None:
    """Get a single module by ID."""
    return ModuleRecord.get_module_by_id(module_id)


def create_module(data: dict) -> ModuleRecord:
    """Create a new module."""
    return ModuleRecord.create(**data)


def update_module(module_id: str, data: dict) -> ModuleRecord | None:
    """Update an existing module."""
    module = ModuleRecord.get_module_by_id(module_id)
    if not module:
        return None

    for key, value in data.items():
        if hasattr(module, key) and key not in ("id", "created_at", "updated_at"):
            setattr(module, key, value)

    db.session.commit()
    return module


def delete_module(module_id: str) -> bool:
    """Delete a module."""
    module = ModuleRecord.get_module_by_id(module_id)
    if not module:
        return False

    can_delete, message = module.can_delete
    if not can_delete:
        return False

    db.session.delete(module)
    db.session.commit()
    return True