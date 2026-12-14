"""
Module Service - Services for module management using ModuleRecord.

Replaces separate Module, ModuleDefinition, and TenantModule services
with a unified ModuleRecord-based approach.
"""

from backend.core.models.module_record import ModuleRecord


class ModuleService:
    """Service layer for ModuleRecord operations."""

    @staticmethod
    def get_available_modules() -> list[ModuleRecord]:
        """Get all available (active) modules."""
        return ModuleRecord.query.filter(
            ModuleRecord.status == "published",
            not ModuleRecord.is_core,
        ).order_by(ModuleRecord.category, ModuleRecord.menu_position).all()

    @staticmethod
    def get_module_by_id(module_id: str) -> ModuleRecord | None:
        """Get a module record by its name/id."""
        return ModuleRecord.query.filter_by(name=module_id).first()

    @staticmethod
    def get_modules_by_category(category: str) -> list[ModuleRecord]:
        """Get modules filtered by category."""
        return ModuleRecord.query.filter(
            ModuleRecord.category == category,
            not ModuleRecord.is_core,
        ).order_by(ModuleRecord.menu_position).all()

    @staticmethod
    def get_core_modules() -> list[ModuleRecord]:
        """Get all core modules (system, non-removable)."""
        return ModuleRecord.query.filter_by(is_core=True).all()

    @staticmethod
    def get_builtin_modules() -> list[ModuleRecord]:
        """Get all builtin modules."""
        return ModuleRecord.query.filter_by(category="builtin").all()

    @staticmethod
    def get_premium_modules() -> list[ModuleRecord]:
        """Get all premium modules."""
        return ModuleRecord.query.filter_by(category="premium").all()

    @staticmethod
    def check_plan_compatibility(tenant_plan: str, module: ModuleRecord) -> bool:
        """Check if a tenant's plan allows this module."""
        # Simple compatibility check based on plan_required
        if not module.plan_required:
            return True
        # Basic plan mapping - expand as needed
        plan_map = {
            "starter": ["custom", "basic"],
            "professional": ["custom", "basic", "premium"],
            "enterprise": ["custom", "basic", "premium", "package"],
        }
        allowed = plan_map.get(tenant_plan, [])
        return module.type in allowed

    @staticmethod
    def check_dependencies(tenant_id: int, module: ModuleRecord) -> list[str]:
        """Check module dependencies for a tenant."""
        missing = []
        for dep_module_id in (module.dependencies or []):
            dep_module = ModuleRecord.query.filter_by(name=dep_module_id).first()
            if not dep_module:
                missing.append(dep_module_id)
            elif dep_module.is_core:
                # Core modules are always available
                pass
            else:
                # Check if dependency is enabled for this tenant
                enabled = ModuleRecord.get_enabled_for_tenant(tenant_id)
                if dep_module not in enabled:
                    missing.append(dep_module_id)
        return missing

    @staticmethod
    def get_module(module_id: str) -> ModuleRecord | None:
        """Get module by ID (alias for get_module_by_id)."""
        return ModuleService.get_module_by_id(module_id)

    @staticmethod
    def get_enabled_modules() -> list[ModuleRecord]:
        """Get all modules enabled across tenants."""
        return ModuleRecord.get_enabled_modules()

    @staticmethod
    def enable_module_for_tenant(module_id: str, tenant_id: int,
                                 license_key: str = None, config: dict = None) -> ModuleRecord | None:
        """Enable a module for a specific tenant."""
        module = ModuleRecord.get_module_by_id(module_id)
        if not module:
            return None

        return ModuleRecord.enable_for_tenant(module, tenant_id, license_key, config)

    @staticmethod
    def disable_module_for_tenant(module_id: str, tenant_id: int) -> ModuleRecord | None:
        """Disable a module for a specific tenant."""
        module = ModuleRecord.get_module_by_id(module_id)
        if not module:
            return None

        return ModuleRecord.disable_for_tenant(module, tenant_id)

    @staticmethod
    def module_exists(module_id: str) -> bool:
        """Check if a module exists."""
        return ModuleRecord.query.filter_by(name=module_id).first() is not None

    @staticmethod
    def module_is_core(module_id: str) -> bool:
        """Check if a module is a core module."""
        module = ModuleRecord.get_module_by_id(module_id)
        return module.is_core if module else False

    @staticmethod
    def module_is_published(module_id: str) -> bool:
        """Check if a module is published."""
        module = ModuleRecord.get_module_by_id(module_id)
        return module.is_published if module else False
