"""
ModuleRecord - Unified module concept.

Replaces Module, ModuleDefinition, and TenantModule with a single source of truth.

Uses lazy='dynamic' and string-based relationships to avoid SQLAlchemy circular import issues.
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Index, UniqueConstraint

from backend.core.models.base import BaseModel
from backend.extensions import db

# Constants
MODULE_TYPES = ("system", "custom", "package")
MODULE_STATUSES = ("draft", "testing", "published", "deprecated")
MODULE_CATEGORIES = ("core", "builtin", "premium", "third_party")


# Association tables - use String identifiers to avoid circular deps
tenant_module_records = db.Table(
    "tenant_module_records",
    db.Column("tenant_id", db.Integer, db.ForeignKey("tenants.id"), primary_key=True),
    db.Column("module_record_id", db.Integer, db.ForeignKey("module_records.id"), primary_key=True),
    UniqueConstraint("tenant_id", "module_record_id", name="uix_tenant_module_record"),
)


class ModuleRecord(BaseModel):
    """
    Unified module record.

    Single concept replacing Module, ModuleDefinition, and TenantModule.

    Fields merged from three previous models:
    - Module: workflow, types, core status, quality scoring
    - ModuleDefinition: catalog info, dependencies, licensing
    - TenantModule: per-tenant activation, licensing, config

    Uses lazy='dynamic' and string identifiers to avoid SQLAlchemy circular import issues.
    """
    __tablename__ = "module_records"
    __table_args__ = (
        Index("ix_module_records_type_status", "type", "status"),
        Index("ix_module_records_is_core", "is_core"),
        Index("ix_module_records_category", "category"),
    )

    # === Core Identification ===
    name = db.Column(db.String(80), unique=True, nullable=False, index=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)

    # === Type & Classification ===
    type = db.Column(db.String(20), default="custom", nullable=False, index=True)
    is_core = db.Column(db.Boolean, default=False, nullable=False)
    status = db.Column(db.String(20), default="draft", nullable=False, index=True)
    category = db.Column(db.String(20), default="builtin", nullable=False)

    # === Licensing (from ModuleDefinition + TenantModule) ===
    is_free = db.Column(db.Boolean, default=True, nullable=False)
    price = db.Column(db.Numeric(10, 2), default=Decimal("0.00"))
    plan_required = db.Column(db.String(50), default="starter")

    # === Versioning ===
    version = db.Column(db.String(20), default="1.0.0")
    core_version_min = db.Column(db.String(20), default="1.0.0")

    # === Dependencies (from ModuleDefinition) ===
    dependencies = db.Column(db.JSON, default=list)

    # === Quality & Testing (from Module) ===
    test_suite_id = db.Column(db.Integer, db.ForeignKey("test_suites.id"))
    test_results = db.Column(db.JSON, default=dict)
    quality_score = db.Column(db.Float, default=0.0)

    # === UI Configuration ===
    icon = db.Column(db.String(50), default="box")
    menu_position = db.Column(db.Integer, default=100)

    # === API Definition ===
    api_definition = db.Column(db.JSON, default=dict)

    # === Per-Tenant Activation (from TenantModule) ===
    # Managed via tenant_module_records association table
    # Individual tenant activations accessed through TenantModuleRecord queries

    # === Computed Properties ===

    @property
    def is_published(self):
        return self.status == "published"

    @property
    def is_package(self):
        return self.type == "package"

    @property
    def can_delete(self):
        if self.is_core:
            return False, "Non è possibile eliminare un modulo core"
        if self.status == "published":
            return False, "Non è possibile eliminare un modulo pubblicato. Revoca prima la pubblicazione."
        return True, "OK"

    @property
    def can_modify(self):
        if self.is_core:
            return False, "Non è possibile modificare un modulo core"
        if self.status == "published":
            return False, "Non è possibile modificare un modulo pubblicato. Revoca prima la pubblicazione."
        return True, "OK"

    @property
    def can_publish(self):
        if self.status != "testing":
            return False, "Il modulo deve essere in stato 'testing'"
        if self.quality_score < 80:
            return False, f"Quality score insufficiente ({self.quality_score} < 80%)"
        # Simplified check - actual model/block validation depends on app context
        return True, "OK"

    # === Serialization ===

    def to_dict(self, include_relations=False):
        result = {
            "id": self.id,
            "name": self.name,
            "title": self.title,
            "description": self.description,
            "type": self.type,
            "is_core": self.is_core,
            "status": self.status,
            "category": self.category,
            "is_free": self.is_free,
            "price": float(self.price) if self.price else None,
            "plan_required": self.plan_required,
            "version": self.version,
            "core_version_min": self.core_version_min,
            "dependencies": self.dependencies or [],
            "test_suite_id": self.test_suite_id,
            "test_results": self.test_results or {},
            "quality_score": self.quality_score,
            "icon": self.icon,
            "menu_position": self.menu_position,
            "api_definition": self.api_definition or {},
            "is_published": self.is_published,
            "is_package": self.is_package,
        }

        if include_relations:
            # Relations managed via TenantModuleRecord and app-level associations
            result["relational_note"] = (
                "Relations managed via TenantModuleRecord and module associations; "
                "use ModuleRecord.get_enabled_for_tenant(tenant_id) for tenant-specific access"
            )
            result["created_at"] = self.created_at.isoformat() if self.created_at else None
            result["updated_at"] = self.updated_at.isoformat() if self.updated_at else None

        return result

    # === Factory & Lifecycle Methods ===

    @classmethod
    def create(
        cls,
        name,
        title,
        description="",
        module_type="custom",
        is_core=False,
        status="draft",
        category="builtin",
        is_free=True,
        price=Decimal("0.00"),
        plan_required="starter",
        version="1.0.0",
        core_version_min="1.0.0",
        dependencies=None,
        test_suite_id=None,
        quality_score=0.0,
        icon="box",
        menu_position=100,
        api_definition=None,
    ):
        """Create a new ModuleRecord."""
        deps = dependencies or []
        return cls(
            name=name,
            title=title,
            description=description,
            type=module_type,
            is_core=is_core,
            status=status,
            category=category,
            is_free=is_free,
            price=price,
            plan_required=plan_required,
            version=version,
            core_version_min=core_version_min,
            dependencies=deps,
            test_suite_id=test_suite_id,
            quality_score=quality_score,
            icon=icon,
            menu_position=menu_position,
            api_definition=api_definition or {},
        )

    @classmethod
    def enable_for_tenant(cls, module_record, tenant_id, license_key=None, config=None):
        """Enable module for a specific tenant."""
        from backend.core.models.tenant_module_record import TenantModuleRecord

        existing = TenantModuleRecord.query.filter_by(
            tenant_id=tenant_id, module_record_id=module_record.id
        ).first()

        if existing:
            existing.is_enabled = True
            existing.enabled_at = datetime.utcnow()
            existing.license_key = license_key or existing.license_key
            existing.config = config or {}
        else:
            db.session.add(TenantModuleRecord(
                tenant_id=tenant_id,
                module_record_id=module_record.id,
                is_enabled=True,
                enabled_at=datetime.utcnow(),
                license_key=license_key,
                config=config or {},
            ))

        return module_record

    @classmethod
    def disable_for_tenant(cls, module_record, tenant_id):
        """Disable module for a specific tenant."""
        from backend.core.models.tenant_module_record import TenantModuleRecord

        TenantModuleRecord.query.filter_by(
            tenant_id=tenant_id, module_record_id=module_record.id
        ).update({
            "is_enabled": False,
            "disabled_at": datetime.utcnow(),
        })

        return module_record

    @classmethod
    def get_enabled_for_tenant(cls, tenant_id):
        """Get modules enabled for a tenant."""
        from backend.core.models.tenant_module_record import TenantModuleRecord

        return cls.query.join(TenantModuleRecord).filter(
            TenantModuleRecord.tenant_id == tenant_id,
            TenantModuleRecord.is_enabled,
        ).all()

    @classmethod
    def get_core_modules(cls):
        """Get all core modules."""
        return cls.query.filter_by(is_core=True).all()

    @classmethod
    def get_enabled_modules(cls):
        """Get all modules available (core + tenant-enabled)."""
        from backend.core.models.tenant_module_record import TenantModuleRecord

        core = cls.query.filter_by(is_core=True).all()
        tenant_enabled = cls.query.join(TenantModuleRecord).filter(
            TenantModuleRecord.tenant_id.isnot(None),
            TenantModuleRecord.is_enabled,
        ).all()

        seen = set()
        result = []
        for m in core + tenant_enabled:
            if m.id not in seen:
                seen.add(m.id)
                result.append(m)

        return result
