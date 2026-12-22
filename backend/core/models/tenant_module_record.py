# mypy: disable-error-code="name-defined"
"""Per-tenant activation of a :class:`ModuleRecord`."""

from datetime import UTC, datetime

from sqlalchemy.orm import relationship

from backend.core.models.module_record import tenant_module_records
from backend.extensions import db


class TenantModuleRecord(db.Model):
    """Association entity carrying activation state and tenant configuration."""

    __table__ = tenant_module_records

    tenant = relationship(
        "backend.core.models.tenant.Tenant",
        backref=db.backref("module_records", lazy="dynamic"),
    )
    module_record = relationship(
        "backend.core.models.module_record.ModuleRecord",
        backref=db.backref("tenant_records", lazy="dynamic"),
    )

    def __repr__(self) -> str:
        return (
            f"<TenantModuleRecord tenant={self.tenant_id} "
            f"module={self.module_record_id} enabled={self.is_enabled}>"
        )

    def to_dict(self) -> dict:
        return {
            "tenant_id": self.tenant_id,
            "module_record_id": self.module_record_id,
            "is_enabled": self.is_enabled,
            "enabled_at": self.enabled_at.isoformat() if self.enabled_at else None,
            "disabled_at": self.disabled_at.isoformat() if self.disabled_at else None,
            "license_key": self.license_key,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "config": self.config or {},
        }

    @classmethod
    def enable_for_tenant(
        cls,
        module_record,
        tenant_id: int,
        license_key: str | None = None,
        config: dict | None = None,
    ) -> "TenantModuleRecord":
        """Enable ``module_record`` for ``tenant_id`` and return the activation."""
        activation = cls.query.filter_by(
            tenant_id=tenant_id, module_record_id=module_record.id
        ).first()
        now = datetime.now(UTC)
        if activation is None:
            activation = cls(
                tenant_id=tenant_id,
                module_record_id=module_record.id,
                license_key=license_key,
                config=config or {},
            )
            db.session.add(activation)
        activation.is_enabled = True
        activation.enabled_at = now
        activation.disabled_at = None
        if license_key is not None:
            activation.license_key = license_key
        if config is not None:
            activation.config = config
        return activation

    @classmethod
    def disable_for_tenant(cls, module_record, tenant_id: int) -> bool:
        """Disable ``module_record`` for ``tenant_id``; return whether it existed."""
        activation = cls.query.filter_by(
            tenant_id=tenant_id, module_record_id=module_record.id
        ).first()
        if activation is None:
            return False
        activation.is_enabled = False
        activation.disabled_at = datetime.now(UTC)
        return True
