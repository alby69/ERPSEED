"""
ERPSeed Backend Application Factory
-----------------------------------
This module initializes the Flask application, configures extensions,
registers blueprints, and sets up middleware and global error handlers.
"""

import decimal
import os
from datetime import timedelta
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request
from flask.json.provider import DefaultJSONProvider
from flask_babel import Babel
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

# Import new architectural components
from backend.core.container import ServiceContainer
from backend.modules.ai.infrastructure.models import AIConversation
from backend.modules.analytics.infrastructure.models import ChartLibraryConfig
from backend.modules.builder.infrastructure.models import (
    SysAction,
    SysChart,
    SysComponent,
    SysDashboard,
    SysField,
    SysModel,
    SysModelVersion,
    SysView,
)
from backend.modules.entities.soggetto import Soggetto
from backend.modules.logistics.infrastructure.models import Carrier, Incoterm
from backend.modules.outbox.infrastructure.models import OutboxEvent, ProcessedEvent
from backend.modules.products.infrastructure.models import Product
from backend.modules.products.infrastructure.models import ProductStockModel as ProductStock
from backend.modules.projects.infrastructure.models import Project
from backend.modules.purchases.infrastructure.models import PurchaseOrder, PurchaseOrderLine
from backend.modules.sales.infrastructure.models import SalesOrder, SalesOrderLine

# Import Models from organized models package
from backend.modules.users.infrastructure.models import User, UserRole

from .app import CompositionRoot
from .app.plugin_registry import PluginRegistry, create_plugin_manager

# Import Core API blueprints
from .core.api.auth import auth_bp as core_auth_bp
from .core.api.custom_modules import blp as custom_modules_bp
from .core.api.document_totals import document_totals_bp
from .core.api.import_export import blp as import_export_bp
from .core.api.module_api import blp as module_api_bp
from .core.api.modules import blp as modules_bp
from .core.api.pdf import pdf_bp
from .core.api.system import blp as system_bp
from .core.api.system import global_blp as global_search_bp
from .core.api.tenant import tenant_bp
from .core.api.test_runner import blp as test_runner_bp
from .core.middleware.rate_limit import rate_limit_middleware

# Import Core Middleware
from .core.middleware.rls_setter import init_rls_for_app
from .core.middleware.tenant_middleware import TenantMiddleware
from .core.services.tenant.tenant_filter import scope_queries  # noqa: F401 - registers do_orm_execute
from .extensions import api, cache, db, jwt, ma, migrate, socketio  # Import cache

# Import Marketplace API (legacy platform package, not yet a module manifest)
from .marketplace.api import blp as marketplace_api_blp

# Import Marketplace Models
from .marketplace.models import (
    Author,
    BlockListing,
    Category,
    PaymentTransaction,
    Review,
    create_default_categories,
)

# Import Builder Models (Archetype, Component, Block)
from .modules.builder.models import (
    Archetype,
    Block,
    BlockRelationship,
    Component,
    create_system_archetypes,
)
from .shared.events.event_bus import get_event_bus


class CustomJSONProvider(DefaultJSONProvider):
    def default(self, o: Any) -> Any:
        if isinstance(o, decimal.Decimal):
            return float(o)
        if callable(o):
            import logging

            logging.getLogger(__name__).error(
                f"JSON serialization error: callable type={type(o)}, obj={o}"
            )
            return str(o)
        return super().default(o)


def create_app(db_url=None):
    """
    Factory function to create and configure the Flask application.

    Args:
        db_url (str, optional): Database URL. Defaults to environment variable.

    Returns:
        Flask: The configured Flask application instance.
    """

    # Configure Marshmallow schema name resolver to avoid name conflicts in OpenAPI spec
    def schema_name_resolver(schema):
        """
        Resolves schema names for OpenAPI documentation to prevent conflicts.
        """
        # Strettamente basato sul suggerimento della chat per risolvere i warning di apispec
        cls_name = schema.__class__.__name__
        module_name = getattr(schema, "__module__", "common").split(".")[-1]

        # Se il nome finisce con Schema lo togliamo per pulizia nel generare l'OpenAPI
        if cls_name.endswith("Schema"):
            display_name = cls_name[:-6]
        else:
            display_name = cls_name

        # Nome unico: Classe + Modulo (es. AuthResponse_auth),
        # truncate to avoid exceeding the limit
        return f"{display_name}_{module_name}"

    app = Flask(__name__)
    app.url_map.strict_slashes = False

    # --- Configuration ---
    app.config["API_TITLE"] = "ERPSeed API"
    app.config["API_VERSION"] = "v1"
    app.config["OPENAPI_VERSION"] = "3.0.3"
    app.config["OPENAPI_URL_PREFIX"] = "/"
    app.config["OPENAPI_SWAGGER_UI_PATH"] = "/swagger-ui"
    app.config["OPENAPI_SWAGGER_UI_URL"] = (
        "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    )
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url or os.getenv(
        "DATABASE_URL", "sqlite:///data.db"
    )
    jwt_secret_key = os.getenv("JWT_SECRET_KEY")
    if not jwt_secret_key or len(jwt_secret_key) < 32:
        raise ValueError(
            "JWT_SECRET_KEY must be set and be at least 32 characters long"
        )

    app.config["PROPAGATE_EXCEPTIONS"] = True
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
    app.config["JWT_TOKEN_LOCATION"] = ["headers"]
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=24)
    app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=30)
    app.config["GEOCODED_ME_BASE_URL"] = os.getenv(
        "GEOCODED_ME_BASE_URL", "https://api.geocoded.me"
    )
    app.config["OPENROUTESERVICE_API_KEY"] = os.getenv("OPENROUTESERVICE_API_KEY", "")

    # --- Custom JSON Provider ---
    # Standardizes JSON serialization for Decimal and other types
    app.json_provider_class = CustomJSONProvider
    app.json = app.json_provider_class(app)

    # --- CORS Configuration ---
    # Initialize CORS before other extensions that might handle requests,
    # to ensure it can properly handle preflight OPTIONS requests.
    # In production, origins should be restricted via environment variable.
    # Origins are read from CORS_ORIGINS environment variable.

    cors_origins = os.environ.get(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")

    CORS(
        app,
        resources={r"/*": {"origins": cors_origins}},
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization", "X-Requested-With", "X-Tenant-ID"],
        expose_headers=["X-Total-Count", "X-Pages", "X-Current-Page", "X-Per-Page", "Content-Range"],
        supports_credentials=True,
    )

    # --- Initialize Extensions ---
    db.init_app(app)
    migrate.init_app(app, db)
    api.init_app(app)

    # --- Redis Cache ---
    app.config["CACHE_TYPE"] = os.getenv("CACHE_TYPE", "SimpleCache")
    app.config["CACHE_REDIS_URL"] = os.getenv("CACHE_REDIS_URL", "redis://localhost:6379/0")
    app.config["CACHE_DEFAULT_TIMEOUT"] = int(os.getenv("CACHE_DEFAULT_TIMEOUT", "300"))
    app.config["CACHE_KEY_PREFIX"] = "erpseed:"
    cache.init_app(app)

    # --- Initialize Core Services & New Plugin System ---
    container = ServiceContainer()
    app.container = container  # Attach to app for global access

    event_bus = get_event_bus()
    modules_dir = Path(__file__).resolve().parent / "modules"
    default_module_state = Path(app.instance_path) / "modules.yaml"
    module_state_path = Path(
        os.getenv("ERPSEED_MODULES_STATE", str(default_module_state))
    )
    composition_root = CompositionRoot(
        modules_dir,
        state_path=module_state_path,
        event_bus=event_bus,
    )
    app.extensions["erpseed"] = composition_root

    from .shared.events.handlers.read_model_handler import register_read_model_handlers

    register_read_model_handlers(event_bus)
    module_registry = composition_root.module_registry
    if module_registry.is_enabled("sales"):
        from .modules.sales.listeners import register_sales_event_listeners

        register_sales_event_listeners(event_bus)

    if module_registry.is_enabled("outbox"):
        from backend.modules.outbox.application.consumers import register_core_consumers

        register_core_consumers(event_bus)

        from backend.modules.outbox.cli import register_outbox_cli

        register_outbox_cli(app)

    container.register("event_bus", lambda: event_bus, singleton=True)
    container.register("db", lambda: db, singleton=True)

    plugin_manager = create_plugin_manager(
        app=app,
        api=api,
        container=container,
        enabled_modules=module_registry.enabled_names(),
    )
    container.register("plugin_manager", lambda: plugin_manager, singleton=True)
    # --- End New System Init ---

    # Configure Marshmallow schema name resolver AFTER api.init_app to avoid serialization in spec
    spec = getattr(api, "spec", None)
    if spec is not None:
        plugins = getattr(spec, "plugins", None)
        if plugins is not None:
            for plugin in plugins:
                if hasattr(plugin, "schema_name_resolver"):
                    plugin.schema_name_resolver = schema_name_resolver
                    break

    jwt.init_app(app)
    ma.init_app(app)

    # Create test tables if they don't exist
    with app.app_context():
        from backend.core.models.test_models import (
            ModuleStatusHistory,
            TestCase,
            TestExecution,
            TestSuite,
        )

        db.create_all()

        # Add missing columns to existing tables
        # using a cross-compatible way (SQLAlchemy inspector)
        from sqlalchemy import inspect, text

        def add_column_if_not_exists(table_name, column_name, column_type):
            try:
                inspector = inspect(db.engine)
                if table_name not in inspector.get_table_names():
                    return

                columns = [c["name"] for c in inspector.get_columns(table_name)]
                if column_name not in columns:
                    db.session.execute(
                        text(
                            f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"
                        )
                    )
                    db.session.commit()
            except Exception as e:
                db.session.rollback()
                print(f"Error adding {table_name}.{column_name}: {e}")

        with app.app_context():
            add_column_if_not_exists("sys_dashboards", "updated_at", "TIMESTAMP")
            add_column_if_not_exists("sys_models", "updated_at", "TIMESTAMP")
            add_column_if_not_exists("sys_fields", "created_at", "TIMESTAMP")
            add_column_if_not_exists("sys_fields", "updated_at", "TIMESTAMP")

            # Sales Orders enhancements
            add_column_if_not_exists("sales_orders", "pricelist_id", "INTEGER")
            add_column_if_not_exists("sales_orders", "currency_id", "VARCHAR(10)")
            add_column_if_not_exists("sales_orders", "payment_term_id", "INTEGER")
            add_column_if_not_exists("sales_orders", "billing_address_id", "INTEGER")
            add_column_if_not_exists("sales_orders", "shipping_address_id", "INTEGER")
            add_column_if_not_exists("sales_orders", "salesperson_id", "INTEGER")
            add_column_if_not_exists("sales_orders", "customer_reference", "VARCHAR(100)")
            add_column_if_not_exists("sales_orders", "warehouse_id", "INTEGER")

            add_column_if_not_exists("sales_order_lines", "discount_percent", "FLOAT")
            add_column_if_not_exists("sales_order_lines", "tax_id", "INTEGER")
            add_column_if_not_exists("sales_order_lines", "uom_id", "INTEGER")

            # Purchase Orders enhancements
            add_column_if_not_exists("purchase_orders", "currency_id", "VARCHAR(10)")
            add_column_if_not_exists("purchase_orders", "payment_term_id", "INTEGER")
            add_column_if_not_exists("purchase_orders", "buyer_id", "INTEGER")
            add_column_if_not_exists("purchase_orders", "supplier_reference", "VARCHAR(100)")
            add_column_if_not_exists("purchase_orders", "landing_costs", "FLOAT")

            add_column_if_not_exists("purchase_order_lines", "discount_percent", "FLOAT")
            add_column_if_not_exists("purchase_order_lines", "tax_id", "INTEGER")
            add_column_if_not_exists("purchase_order_lines", "uom_id", "INTEGER")
            add_column_if_not_exists("purchase_order_lines", "expected_delivery_date", "DATE")

        # --- HR Module: add tenant_id columns (T0.3) ---
        # These tables previously had no tenant_id, allowing cross-tenant data leakage.
        # Adding tenant_id and letting the ORM scoping (T0.2) enforce isolation.
        add_column_if_not_exists("hr_departments", "tenant_id", "INTEGER")
        add_column_if_not_exists("hr_employees", "tenant_id", "INTEGER")
        add_column_if_not_exists("hr_attendance", "tenant_id", "INTEGER")
        add_column_if_not_exists("hr_leave_requests", "tenant_id", "INTEGER")
        add_column_if_not_exists("hr_payroll_periods", "tenant_id", "INTEGER")
        add_column_if_not_exists("hr_payslips", "tenant_id", "INTEGER")
        add_column_if_not_exists("hr_payslip_lines", "tenant_id", "INTEGER")
        add_column_if_not_exists("hr_courses", "tenant_id", "INTEGER")
        add_column_if_not_exists("hr_training_records", "tenant_id", "INTEGER")
        add_column_if_not_exists("hr_certifications", "tenant_id", "INTEGER")
        add_column_if_not_exists("hr_skills", "tenant_id", "INTEGER")
        add_column_if_not_exists("hr_skill_matrix", "tenant_id", "INTEGER")

        # --- T0.3: Add tenant_id to tables lacking it (classified per plan) ---
        # Global lookup tables that are legitimately tenant-agnostic
        # (comuni, regioni, tenants - meta table)

        # Tables needing tenant isolation for multi-tenant security
        add_column_if_not_exists("ai_conversations", "tenant_id", "INTEGER")
        add_column_if_not_exists("marketplace_authors", "tenant_id", "INTEGER")
        add_column_if_not_exists("marketplace_categories", "tenant_id", "INTEGER")
        add_column_if_not_exists("marketplace_listings", "tenant_id", "INTEGER")
        add_column_if_not_exists("marketplace_payments", "tenant_id", "INTEGER")
        add_column_if_not_exists("marketplace_reviews", "tenant_id", "INTEGER")
        add_column_if_not_exists("module_blocks", "tenant_id", "INTEGER")
        add_column_if_not_exists("module_models", "tenant_id", "INTEGER")
        add_column_if_not_exists("module_packages", "tenant_id", "INTEGER")
        add_column_if_not_exists("module_projects", "tenant_id", "INTEGER")
        add_column_if_not_exists("module_status_history", "tenant_id", "INTEGER")
        add_column_if_not_exists("modules", "tenant_id", "INTEGER")
        add_column_if_not_exists("product_stocks", "tenant_id", "INTEGER")
        add_column_if_not_exists("project_members", "tenant_id", "INTEGER")
        add_column_if_not_exists("projects", "tenant_id", "INTEGER")
        add_column_if_not_exists("regioni", "tenant_id", "INTEGER")  # already global, but adding for consistency
        add_column_if_not_exists("soggetti_contatti", "tenant_id", "INTEGER")
        add_column_if_not_exists("soggetti_indirizzi", "tenant_id", "INTEGER")
        add_column_if_not_exists("soggetti_ruoli", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_actions", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_archetypes", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_block_relationships", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_builder_components", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_charts", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_components", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_dashboards", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_fields", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_model_versions", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_models", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_read_models", "tenant_id", "INTEGER")
        add_column_if_not_exists("sys_views", "tenant_id", "INTEGER")
        add_column_if_not_exists("test_cases", "tenant_id", "INTEGER")
        add_column_if_not_exists("test_executions", "tenant_id", "INTEGER")
        add_column_if_not_exists("test_suites", "tenant_id", "INTEGER")
        add_column_if_not_exists("vie", "tenant_id", "INTEGER")

    # --- Initialize Middleware ---
    rate_limit_middleware(app)

    # --- Initialize Tenant Middleware ---
    TenantMiddleware.init_app(app)

    # --- Initialize transaction-scoped RLS context (PostgreSQL only) ---
    init_rls_for_app(app)

    # --- Initialize Babel ---
    app.config["BABEL_TRANSLATION_DIRECTORIES"] = "translations"

    def get_locale():
        """
        Determines the best locale for the user based on request headers.
        """
        # Get language from header Accept-Language
        return (
            request.accept_languages.best_match(["en", "it"])
            if request.accept_languages
            else "en"
        )

    Babel(app, locale_selector=get_locale)

    @jwt.expired_token_loader
    def expired_token_callback(_jwt_header, _jwt_payload):
        return jsonify(
            {"message": "The token has expired.", "error": "token_expired"}
        ), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify(
            {"message": "Signature verification failed.", "error": "invalid_token"}
        ), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify(
            {
                "description": "Request does not contain an access token.",
                "error": "authorization_required",
            }
        ), 401

    socketio.init_app(app, cors_allowed_origins="*")

    # --- Global Error Handler ---
    from backend.shared.exceptions import (
        FlaskERPException,
        ValidationError,
        NotFoundError,
        AuthenticationError,
        AuthorizationError,
        ConflictError,
        ServiceUnavailableError,
    )

    @app.errorhandler(FlaskERPException)
    def handle_ferp_exception(e):
        return jsonify(
            {
                "code": e.code,
                "name": e.code,
                "message": e.message,
                "details": getattr(e, "details", None),
            }
        ), _map_code_to_status(e.code)

    @app.errorhandler(Exception)
    def handle_exception(e):
        # Pass through HTTP errors
        from werkzeug.exceptions import HTTPException
        if isinstance(e, HTTPException):
            return jsonify(
                {
                    "code": e.code,
                    "name": e.name,
                    "description": e.description,
                }
            ), e.code or 500
        # Log and return JSON for 500 errors
        import traceback

        print(traceback.format_exc())
        return jsonify(
            {
                "code": 500,
                "name": "InternalServerError",
                "message": "An unexpected error occurred",
                "details": None,
            }
        ), 500

    # --- Register Blueprints ---
    # Centralized API v1 prefix
    API_V1_PREFIX = "/api/v1"

    # Core API
    api.register_blueprint(core_auth_bp, url_prefix=f"{API_V1_PREFIX}/auth")
    api.register_blueprint(document_totals_bp)
    api.register_blueprint(tenant_bp, url_prefix=f"{API_V1_PREFIX}/tenant")
    api.register_blueprint(modules_bp, url_prefix=f"{API_V1_PREFIX}/modules")
    api.register_blueprint(system_bp, url_prefix=f"{API_V1_PREFIX}/system")
    api.register_blueprint(global_search_bp)
    api.register_blueprint(pdf_bp, url_prefix=f"{API_V1_PREFIX}/pdf")
    api.register_blueprint(test_runner_bp, url_prefix=f"{API_V1_PREFIX}/tests")
    api.register_blueprint(
        custom_modules_bp, url_prefix=f"{API_V1_PREFIX}/custom-modules"
    )
    api.register_blueprint(module_api_bp, url_prefix=f"{API_V1_PREFIX}/module-api")
    api.register_blueprint(
        import_export_bp, url_prefix=f"{API_V1_PREFIX}/import-export"
    )

    # Module APIs: declared in each enabled module's manifest.yaml
    composition_root.register_blueprints(api)

    # Marketplace (legacy platform package, not yet a module manifest)
    api.register_blueprint(
        marketplace_api_blp,
        url_prefix=f"{API_V1_PREFIX}/marketplace",
        name="api_marketplace",
    )

    # --- Plugins loaded via create_plugin_manager in app initialization ---
    return app
