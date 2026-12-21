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
    db.Column(
        "module_record_id",
        db.Integer,
        db.ForeignKey("modules.id"),
        primary_key=True,
    ),
    db.Column("is_enabled", db.Boolean, default=False, nullable=False),
    db.Column("enabled_at", db.DateTime),
    db.Column("disabled_at", db.DateTime),
    db.Column("license_key", db.String(255)),
    db.Column("expires_at", db.DateTime),
    db.Column("config", db.JSON, default=dict),
    UniqueConstraint("tenant_id", "module_record_id", name="uix_tenant_module_record"),
)

module_models = db.Table(
    "module_models",
    db.Column("module_id", db.Integer, db.ForeignKey("modules.id"), primary_key=True),
    db.Column("sysmodelId", db.Integer, db.ForeignKey("sys_models.id"), primary_key=True),
)

module_blocks = db.Table(
    "module_blocks",
    db.Column("module_id", db.Integer, db.ForeignKey("modules.id"), primary_key=True),
    db.Column("block_id", db.Integer, db.ForeignKey("blocks.id"), primary_key=True),
)

module_packages = db.Table(
    "module_packages",
    db.Column("package_id", db.Integer, db.ForeignKey("modules.id"), primary_key=True),
    db.Column(
        "contained_module_id",
        db.Integer,
        db.ForeignKey("modules.id"),
        primary_key=True,
    ),
)

module_projects = db.Table(
    "module_projects",
    db.Column("module_id", db.Integer, db.ForeignKey("modules.id"), primary_key=True),
    db.Column("projectId", db.Integer, db.ForeignKey("projects.id"), primary_key=True),
    db.Column("is_enabled", db.Boolean, default=True),
    db.Column("assigned_at", db.DateTime, default=datetime.utcnow),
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
    # Keep the historical table name so existing installations keep their data.
    __tablename__ = "modules"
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

    # === Relations are attached after the target models are imported (see bottom) ===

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
            "projectIds": [p.id for p in self.projects],
            "contained_module_ids": [m.id for m in self.contained_modules],
            "is_published": self.is_published,
            "is_package": self.is_package,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

        if include_relations:
            result["models"] = [m.to_dict() for m in self.models]
            result["blocks"] = [b.to_dict() for b in self.blocks]
            result["projects"] = [{"id": p.id, "name": p.name} for p in self.projects]
            result["contained_modules"] = [
                {"id": m.id, "name": m.name, "title": m.title}
                for m in self.contained_modules
            ]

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
        **kwargs,
    ):
        """Create a new ModuleRecord.

        ``type`` is accepted as an alias of ``module_type`` so the helper remains
        compatible with the previous ``Module.create(**data)`` API.
        """
        deps = dependencies or []
        module_type = kwargs.pop("type", module_type)
        if kwargs:
            raise TypeError(f"Unexpected ModuleRecord fields: {', '.join(kwargs)}")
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

        TenantModuleRecord.enable_for_tenant(
            module_record, tenant_id, license_key=license_key, config=config
        )
        return module_record

    @classmethod
    def disable_for_tenant(cls, module_record, tenant_id):
        """Disable module for a specific tenant."""
        from backend.core.models.tenant_module_record import TenantModuleRecord

        TenantModuleRecord.disable_for_tenant(module_record, tenant_id)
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
    def get_module_by_id(cls, module_id: str):
        """Return a module by its stable name identifier."""
        return cls.query.filter_by(name=module_id).first()

    @classmethod
    def get_available_modules(cls):
        """Get published, non-core modules available in the catalog."""
        return (
            cls.query.filter(cls.status == "published", cls.is_core.is_(False))
            .order_by(cls.category, cls.menu_position)
            .all()
        )

    @classmethod
    def module_exists(cls, module_id: str) -> bool:
        return cls.get_module_by_id(module_id) is not None

    @classmethod
    def module_is_core(cls, module_id: str) -> bool:
        module = cls.get_module_by_id(module_id)
        return bool(module and module.is_core)

    @classmethod
    def module_is_published(cls, module_id: str) -> bool:
        module = cls.get_module_by_id(module_id)
        return bool(module and module.is_published)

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


# Relationships are added once their target classes have been imported, so the
# unified module model keeps the same navigation API as the legacy models.
from backend.modules.builder.infrastructure.models import SysModel  # noqa: E402
from backend.modules.builder.models import Block  # noqa: E402
from backend.modules.projects.infrastructure.models import Project  # noqa: E402

ModuleRecord.models = db.relationship(
    SysModel,
    secondary=module_models,
    backref=db.backref("module_records", lazy="dynamic"),
    lazy="select",
)
ModuleRecord.blocks = db.relationship(
    Block,
    secondary=module_blocks,
    backref=db.backref("module_records", lazy="dynamic"),
    lazy="select",
)
ModuleRecord.projects = db.relationship(
    Project,
    secondary=module_projects,
    backref=db.backref("module_records", lazy="dynamic"),
    lazy="select",
)
ModuleRecord.contained_modules = db.relationship(
    "ModuleRecord",
    secondary=module_packages,
    primaryjoin="ModuleRecord.id == module_packages.c.package_id",
    secondaryjoin="ModuleRecord.id == module_packages.c.contained_module_id",
    backref=db.backref("packages", lazy="dynamic"),
    lazy="select",
)
