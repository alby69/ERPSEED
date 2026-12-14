"""
Module API endpoints using ModuleRecord.
"""
from flask import jsonify, request

from backend.core.models.module_record import ModuleRecord


def list_modules() -> jsonify:
    """List all modules API endpoint."""
    modules = ModuleRecord.get_enabled_modules()
    return jsonify({
        "modules": [m.to_dict(include_relations=False) for m in modules],
        "total": len(modules)
    })


def get_module(module_id: str) -> jsonify:
    """Get module by ID API endpoint."""
    module = ModuleRecord.get_module_by_id(module_id)
    if not module:
        return jsonify({"error": "Module not found"}), 404
    return jsonify({"module": module.to_dict()})


def create_module() -> jsonify:
    """Create module API endpoint."""
    data = request.get_json() or {}
    module = ModuleRecord.create(**data)
    db.session.add(module)
    db.session.commit()
    return jsonify({"module": module.to_dict(), "message": "Module created"})


def update_module(module_id: str) -> jsonify:
    """Update module API endpoint."""
    module = ModuleRecord.get_module_by_id(module_id)
    if not module:
        return jsonify({"error": "Module not found"}), 404

    data = request.get_json() or {}
    for key, value in data.items():
        if hasattr(module, key) and key not in ("id", "created_at", "updated_at"):
            setattr(module, key, value)

    db.session.commit()
    return jsonify({"module": module.to_dict(), "message": "Module updated"})


def delete_module(module_id: str) -> jsonify:
    """Delete module API endpoint."""
    module = ModuleRecord.get_module_by_id(module_id)
    if not module:
        return jsonify({"error": "Module not found"}), 404

    # Check if can delete
    can_delete, message = module.can_delete
    if not can_delete:
        return jsonify({"error": message}), 403

    db.session.delete(module)
    db.session.commit()
    return jsonify({"message": "Module deleted"})


def enable_module(module_id: str, tenant_id: int) -> jsonify:
    """Enable module for tenant API endpoint."""
    module = ModuleRecord.get_module_by_id(module_id)
    if not module:
        return jsonify({"error": "Module not found"}), 404

    ModuleRecord.enable_for_tenant(module, tenant_id)
    return jsonify({"module": module.to_dict(), "message": "Module enabled"})


def disable_module(module_id: str, tenant_id: int) -> jsonify:
    """Disable module for tenant API endpoint."""
    module = ModuleRecord.get_module_by_id(module_id)
    if not module:
        return jsonify({"error": "Module not found"}), 404

    ModuleRecord.disable_for_tenant(module, tenant_id)
    return jsonify({"module": module.to_dict(), "message": "Module disabled"})


def check_module(module_id: str, tenant_id: int) -> jsonify:
    """Check module ownership/API endpoint."""
    module = ModuleRecord.get_module_by_id(module_id)
    if not module:
        return jsonify({"error": "Module not found"}), 404

    owned = check_module_ownership(module_id, tenant_id)
    return jsonify({
        "module": module.to_dict(),
        "owned_by_tenant": owned
    })


def module_exists(module_id: str) -> jsonify:
    """Check if module exists API endpoint."""
    exists = ModuleRecord.module_exists(module_id)
    return jsonify({"exists": exists})


def module_is_core(module_id: str) -> jsonify:
    """Check if module is core API endpoint."""
    is_core = ModuleRecord.module_is_core(module_id)
    return jsonify({"is_core": is_core})


def module_is_published(module_id: str) -> jsonify:
    """Check if module is published API endpoint."""
    is_published = ModuleRecord.module_is_published(module_id)
    return jsonify({"is_published": is_published})
