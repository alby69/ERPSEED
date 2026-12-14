"""
Tenant Module Service using ModuleRecord.

Replaces separate TenantModule service with ModuleRecord-based approach.
"""

from backend.core.models.module_record import ModuleRecord
from backend.core.models.tenant_module_record import TenantModuleRecord


class TenantModuleService:
    """Service layer for tenant module operations."""

    @staticmethod
    def get_enabled_modules(tenant_id: int) -> list[ModuleRecord]:
        """Get all modules enabled for a tenant."""
        return ModuleRecord.get_enabled_for_tenant(tenant_id)

    @staticmethod
    def enable_module(module_id: str, tenant_id: int,
                      license_key: str = None, config: dict = None) -> ModuleRecord | None:
        """Enable a module for a tenant."""
        module = ModuleRecord.get_module_by_id(module_id)
        if not module:
            return None

        return ModuleRecord.enable_for_tenant(module, tenant_id, license_key, config)

    @staticmethod
    def disable_module(module_id: str, tenant_id: int) -> ModuleRecord | None:
        """Disable a module for a tenant."""
        module = ModuleRecord.get_module_by_id(module_id)
        if not module:
            return None

        return ModuleRecord.disable_for_tenant(module, tenant_id)

    @staticmethod
    def is_module_enabled(module_id: str, tenant_id: int) -> bool:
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

    @staticmethod
    def get_module_activation(module_id: str, tenant_id: int) -> dict | None:
        """Get module activation status for a tenant."""

        activation = TenantModuleRecord.query.filter_by(
            tenant_id=tenant_id,
            module_record_id=ModuleRecord.get_module_by_id(module_id).id if ModuleRecord.get_module_by_id(module_id) else None
        ).first()

        if not activation:
            return None

        module = ModuleRecord.get_module_by_id(module_id)
        return {
            "module_id": module.id if module else None,
            "module_name": module.name if module else None,
            "is_enabled": activation.is_enabled,
            "enabled_at": activation.enabled_at.isoformat() if activation.enabled_at else None,
            "disabled_at": activation.disabled_at.isoformat() if activation.disabled_at else None,
            "license_key": activation.license_key,
            "config": activation.config or {},
        }
