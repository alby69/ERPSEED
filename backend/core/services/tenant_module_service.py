"""Tenant module activation service backed by :class:`ModuleRecord`."""

from datetime import UTC, datetime

from backend.core.models.module_record import ModuleRecord
from backend.core.models.tenant import Tenant
from backend.core.models.tenant_module_record import TenantModuleRecord
from backend.core.services.module_service import (
    LicenseInvalidError,
    ModuleDependencyError,
    ModuleNotFoundError,
    ModuleService,
    PlanNotCompatibleError,
)
from backend.extensions import db


class TenantModuleService:
    """Per-tenant module activation, licensing and configuration."""

    @staticmethod
    def get_enabled_modules(tenant_id: int) -> list[ModuleRecord]:
        """Return core modules plus modules explicitly enabled for the tenant."""
        core = ModuleRecord.query.filter_by(is_core=True).all()
        enabled = ModuleRecord.get_enabled_for_tenant(tenant_id)
        seen: set[int] = set()
        return [
            module
            for module in [*core, *enabled]
            if not (module.id in seen or seen.add(module.id))
        ]

    @staticmethod
    def get_enabled_module_ids(tenant_id: int) -> list[str]:
        return [module.name for module in TenantModuleService.get_enabled_modules(tenant_id)]

    @staticmethod
    def is_module_enabled(tenant_id: int, module_id: str) -> bool:
        module = ModuleRecord.get_module_by_id(module_id)
        if module is None:
            return False
        if module.is_core:
            return True
        activation = TenantModuleRecord.query.filter_by(
            tenant_id=tenant_id, module_record_id=module.id, is_enabled=True
        ).first()
        return activation is not None

    @staticmethod
    def get_tenant_module(tenant_id: int, module_id: str) -> TenantModuleRecord | None:
        module = ModuleRecord.get_module_by_id(module_id)
        if module is None:
            return None
        return TenantModuleRecord.query.filter_by(
            tenant_id=tenant_id, module_record_id=module.id
        ).first()

    @staticmethod
    def enable_module(
        tenant_id: int,
        module_id: str,
        license_key: str | None = None,
        config: dict | None = None,
    ) -> TenantModuleRecord:
        """Enable ``module_id`` for ``tenant_id`` after policy checks."""
        module = ModuleService.get_module_by_id(module_id)
        if module is None:
            raise ModuleNotFoundError(f"Modulo {module_id} non trovato")

        tenant = db.session.get(Tenant, tenant_id)
        if tenant is None:
            raise ValueError(f"Tenant {tenant_id} non trovato")

        if not ModuleService.check_plan_compatibility(tenant.plan, module):
            raise PlanNotCompatibleError(
                f"Piano '{tenant.plan}' non supporta il modulo '{module.name}'. "
                f"Piano richiesto: '{module.plan_required}'"
            )

        missing_dependencies = ModuleService.check_dependencies(tenant_id, module)
        if missing_dependencies:
            raise ModuleDependencyError(
                "Modulo richiede dipendenze non attive: "
                + ", ".join(missing_dependencies)
            )

        if not module.is_free and license_key:
            if not TenantModuleService._validate_license(license_key, tenant_id, module_id):
                raise LicenseInvalidError("Licenza non valida")

        activation = TenantModuleRecord.enable_for_tenant(
            module, tenant_id, license_key=license_key, config=config
        )
        db.session.commit()
        TenantModuleService._notify_plugin(module_id, enabled=True)
        return activation

    @staticmethod
    def disable_module(tenant_id: int, module_id: str) -> bool:
        """Disable ``module_id`` for ``tenant_id`` unless other modules depend on it."""
        module = ModuleService.get_module_by_id(module_id)
        if module is not None and module.is_core:
            raise ValueError("I moduli core non possono essere disattivati")

        activation = TenantModuleService.get_tenant_module(tenant_id, module_id)
        if activation is None or not activation.is_enabled:
            return False

        for enabled_module in TenantModuleService.get_enabled_modules(tenant_id):
            if enabled_module.name == module_id:
                continue
            if module_id in (enabled_module.dependencies or []):
                raise ModuleDependencyError(
                    f"Impossibile disattivare: '{enabled_module.name}' dipende da '{module_id}'"
                )

        activation.is_enabled = False
        activation.disabled_at = datetime.now(UTC)
        db.session.commit()
        TenantModuleService._notify_plugin(module_id, enabled=False)
        return True

    @staticmethod
    def get_module_config(tenant_id: int, module_id: str) -> dict:
        activation = TenantModuleService.get_tenant_module(tenant_id, module_id)
        return activation.config if activation and activation.config else {}

    @staticmethod
    def update_module_config(tenant_id: int, module_id: str, config: dict) -> dict:
        activation = TenantModuleService.get_tenant_module(tenant_id, module_id)
        if activation is None:
            raise ModuleNotFoundError(f"Modulo {module_id} non attivo per questo tenant")

        current_config = dict(activation.config or {})
        current_config.update(config)
        activation.config = current_config
        db.session.commit()
        return activation.config

    @staticmethod
    def get_module_activation(tenant_id: int, module_id: str) -> dict | None:
        activation = TenantModuleService.get_tenant_module(tenant_id, module_id)
        module = ModuleRecord.get_module_by_id(module_id)
        if activation is None:
            return None
        return {
            "module_id": module.name if module else module_id,
            "module_name": module.name if module else None,
            "is_enabled": activation.is_enabled,
            "enabled_at": activation.enabled_at.isoformat() if activation.enabled_at else None,
            "disabled_at": activation.disabled_at.isoformat() if activation.disabled_at else None,
            "license_key": activation.license_key,
            "config": activation.config or {},
        }

    @staticmethod
    def _validate_license(license_key: str, tenant_id: int, module_id: str) -> bool:
        """Basic license validation; replace with a license service when available."""
        return bool(license_key) and len(license_key) >= 10

    @staticmethod
    def _notify_plugin(module_id: str, enabled: bool) -> None:
        try:
            from backend.app.plugin_registry import PluginRegistry

            if enabled:
                PluginRegistry.enable(module_id)
            else:
                PluginRegistry.disable(module_id)
        except Exception:  # pragma: no cover - plugin lifecycle is optional
            pass

    @staticmethod
    def enable_modules_for_new_tenant(
        tenant_id: int, plan: str = "starter"
    ) -> list[TenantModuleRecord]:
        """Enable core and plan-compatible builtin modules for a new tenant."""
        activations = []
        for module in ModuleService.get_core_modules():
            activations.append(TenantModuleService.enable_module(tenant_id, module.name))
        for module in ModuleService.get_builtin_modules():
            if module.is_core:
                continue
            if ModuleService.check_plan_compatibility(plan, module):
                activations.append(TenantModuleService.enable_module(tenant_id, module.name))
        return activations
