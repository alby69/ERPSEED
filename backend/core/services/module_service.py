"""Module service on top of the unified :class:`ModuleRecord` model."""

from decimal import Decimal

from backend.core.models.module_record import ModuleRecord
from backend.extensions import db


class ModuleServiceError(Exception):
    """Base exception for module service errors."""


class ModuleNotFoundError(ModuleServiceError):
    """The requested module does not exist."""


class ModuleDependencyError(ModuleServiceError):
    """A module dependency is not satisfied."""


class PlanNotCompatibleError(ModuleServiceError):
    """The tenant plan does not allow the module."""


class LicenseInvalidError(ModuleServiceError):
    """The supplied module license is invalid."""


PLAN_HIERARCHY = {"starter": 0, "professional": 1, "enterprise": 2}


class ModuleService:
    """System-level operations on module records."""

    @staticmethod
    def get_available_modules() -> list[ModuleRecord]:
        """Return published modules."""
        return (
            ModuleRecord.query.filter_by(status="published")
            .order_by(ModuleRecord.menu_position)
            .all()
        )

    @staticmethod
    def get_module_by_id(module_id: str) -> ModuleRecord | None:
        """Return a module record by its stable name identifier."""
        return ModuleRecord.get_module_by_id(module_id)

    @staticmethod
    def get_modules_by_category(category: str) -> list[ModuleRecord]:
        """Return published modules in ``category``."""
        return (
            ModuleRecord.query.filter_by(category=category, status="published")
            .order_by(ModuleRecord.menu_position)
            .all()
        )

    @staticmethod
    def get_core_modules() -> list[ModuleRecord]:
        return ModuleService.get_modules_by_category("core")

    @staticmethod
    def get_builtin_modules() -> list[ModuleRecord]:
        return ModuleService.get_modules_by_category("builtin")

    @staticmethod
    def get_premium_modules() -> list[ModuleRecord]:
        return ModuleService.get_modules_by_category("premium")

    @staticmethod
    def check_plan_compatibility(tenant_plan: str, module: ModuleRecord) -> bool:
        """Compare tenant and required plans using the plan hierarchy."""
        tenant_level = PLAN_HIERARCHY.get(tenant_plan, 0)
        required_level = PLAN_HIERARCHY.get(module.plan_required, 0)
        return tenant_level >= required_level

    @staticmethod
    def check_dependencies(tenant_id: int, module: ModuleRecord) -> list[str]:
        """Return names of dependencies not enabled for ``tenant_id``."""
        from backend.core.models.tenant_module_record import TenantModuleRecord

        missing = []
        for dependency in module.dependencies or []:
            activation = TenantModuleRecord.query.filter_by(
                tenant_id=tenant_id,
                module_record_id=(
                    ModuleRecord.get_module_by_id(dependency).id
                    if ModuleRecord.get_module_by_id(dependency)
                    else None
                ),
                is_enabled=True,
            ).first()
            if activation is None:
                missing.append(dependency)
        return missing

    @staticmethod
    def register_module(
        module_id: str,
        name: str,
        description: str,
        category: str,
        version: str = "1.0.0",
        is_free: bool = True,
        price: float | None = None,
        plan_required: str = "starter",
        dependencies: list[str] | None = None,
        icon: str = "box",
        menu_position: int = 100,
    ) -> ModuleRecord:
        """Create or update a module record from the legacy registration API."""
        module = ModuleRecord.get_module_by_id(module_id)
        if module is None:
            module = ModuleRecord.create(
                name=module_id,
                title=name,
                description=description,
                status="published",
                category=category,
                version=version,
                is_free=is_free,
                price=Decimal(str(price or 0)),
                plan_required=plan_required,
                dependencies=dependencies or [],
                icon=icon,
                menu_position=menu_position,
            )
            db.session.add(module)
        else:
            module.title = name
            module.description = description
            module.category = category
            module.version = version
            module.is_free = is_free
            module.price = Decimal(str(price or 0))
            module.plan_required = plan_required
            module.dependencies = dependencies or []
            module.icon = icon
            module.menu_position = menu_position
        db.session.commit()
        return module

    @staticmethod
    def unregister_module(module_id: str) -> bool:
        """Deprecate a module record (soft removal)."""
        module = ModuleRecord.get_module_by_id(module_id)
        if module is None:
            return False
        module.status = "deprecated"
        db.session.commit()
        return True

    @staticmethod
    def get_module(module_id: str) -> ModuleRecord | None:
        return ModuleService.get_module_by_id(module_id)

    @staticmethod
    def get_enabled_modules() -> list[ModuleRecord]:
        return ModuleRecord.get_enabled_modules()

    @staticmethod
    def enable_module_for_tenant(
        module_id: str,
        tenant_id: int,
        license_key: str | None = None,
        config: dict | None = None,
    ) -> ModuleRecord | None:
        module = ModuleRecord.get_module_by_id(module_id)
        if module is None:
            return None
        return ModuleRecord.enable_for_tenant(module, tenant_id, license_key, config)

    @staticmethod
    def disable_module_for_tenant(module_id: str, tenant_id: int) -> ModuleRecord | None:
        module = ModuleRecord.get_module_by_id(module_id)
        if module is None:
            return None
        return ModuleRecord.disable_for_tenant(module, tenant_id)

    @staticmethod
    def module_exists(module_id: str) -> bool:
        return ModuleRecord.module_exists(module_id)

    @staticmethod
    def module_is_core(module_id: str) -> bool:
        return ModuleRecord.module_is_core(module_id)

    @staticmethod
    def module_is_published(module_id: str) -> bool:
        return ModuleRecord.module_is_published(module_id)
