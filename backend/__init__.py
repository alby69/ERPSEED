"""
ERPSeed Backend Application Factory
-----------------------------------
This module initializes the Flask application, configures extensions,
registers blueprints, and sets up middleware and global error handlers.
"""

import os
from typing import Any
from pathlib import Path
from datetime import timedelta
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_babel import Babel, gettext as _
from werkzeug.exceptions import HTTPException
from flask.json.provider import DefaultJSONProvider
import decimal

from .extensions import db, socketio, api, jwt, ma, migrate, cache # Import cache

# Import Core Middleware
from .core.middleware.tenant_middleware import TenantMiddleware
from .core.middleware.rate_limit import rate_limit_middleware
from .core.services.query_filter import TenantQueryFilter, SoftDeleteFilter

# Import new architectural components
from backend.core.container import ServiceContainer
from .shared.events.event_bus import get_event_bus
from .app.plugin_registry import PluginRegistry, create_plugin_manager
from .app import CompositionRoot

# Import Models from organized models package
from backend.modules.users.infrastructure.models import User, UserRole
from backend.modules.projects.infrastructure.models import Project
from backend.modules.products.infrastructure.models import Product, ProductStockModel as ProductStock
from backend.modules.sales.infrastructure.models import SalesOrder, SalesOrderLine
from backend.modules.purchases.infrastructure.models import PurchaseOrder, PurchaseOrderLine
from backend.modules.ai.infrastructure.models import AIConversation
from backend.modules.analytics.infrastructure.models import ChartLibraryConfig
from backend.modules.builder.infrastructure.models import SysModel, SysField, SysView, SysComponent, SysAction, SysChart, SysDashboard, SysModelVersion
from backend.core.models.tenant import Tenant
from backend.core.models.tenant_member import TenantMember
from backend.modules.entities.soggetto import Soggetto
from backend.modules.logistics.infrastructure.models import Carrier, Incoterm
from backend.modules.outbox.infrastructure.models import OutboxEvent, ProcessedEvent

# Import Core API blueprints
from .core.api.auth import auth_bp as core_auth_bp
from .core.api.document_totals import document_totals_bp
from .modules.users.api.rest_api import blp as users_bp
from .modules.projects.api.rest_api import blp as projects_bp
from .modules.analytics.api.dashboard_api import blp as dashboard_bp
from .modules.analytics.api.rest_api import blp as analytics_bp
from .modules.dynamic_api.api.rest_api import blp as dynamic_api_bp
from .modules.automation.api.webhooks_api import blp as webhooks_bp
from .modules.automation.api.workflows_api import blp as workflows_bp

# Import module blueprints (HR and Accounting are standard modules now)
from .modules.accounting.api import blp as accounting_bp
from .modules.hr.api import blp as hr_bp

# Import purchases and builder APIs
from .modules.purchases.api.rest_api import blp as purchases_bp
from .modules.builder.api import blp as builder_bp
from .modules.builder.sys_api import blp as builder_init_bp

# Import Core API blueprints (additional)
from .core.api.tenant import tenant_bp
from .core.api.modules import blp as modules_bp
from .core.api.system import blp as system_bp, global_blp as global_search_bp
from .core.api.pdf import pdf_bp
from .core.api.test_runner import blp as test_runner_bp
from .core.api.custom_modules import blp as custom_modules_bp
from .core.api.module_api import blp as module_api_bp
from .core.api.import_export import blp as import_export_bp

# Import new service-based REST APIs
from .modules.products.api.rest_api import blp as products_api_bp
from .modules.sales.api.rest_api import blp as sales_api_bp
from .modules.tax.api.rest_api import blp as tax_api_bp
from .modules.product_categories.api import blp as product_categories_bp
from .modules.uom.api import blp as uom_api_bp
from .modules.pricing.api import blp as pricing_api_bp
from .modules.invoicing.api.rest_api import blp as invoicing_api_bp
from .modules.inventory.api import blp as inventory_management_bp
from .modules.inventory.routes import blp as inventory_bp
from .modules.goods_receipt.api import blp as goods_receipt_bp
from .modules.maturities.api import blp as maturities_bp
from .modules.crm.api import blp as crm_bp
from .modules.contracts.api import blp as contracts_bp
from .modules.manufacturing.api import blp as manufacturing_bp
from .modules.project_management.api import blp as project_management_bp
from .modules.report_designer.api import blp as report_designer_bp
from .modules.vat.api import blp as vat_bp
from .modules.riba.api import blp as riba_bp
from .modules.lot.api import blp as lot_bp
from .modules.purchase_requests.api import blp as purchase_requests_bp
from .modules.purchase_returns.api import blp as purchase_returns_bp
from .modules.mrp.api import blp as mrp_bp
from .modules.fattura_elettronica.api import blp as fattura_elettronica_bp

# Import Entities (Vision Archetypes)
from .modules.entities.routes import (
    soggetto_blp,
    ruolo_blp,
    indirizzo_blp,
    contatto_blp,
)
from .modules.entities.vie_routes import vie_blp
from .modules.geografia.routes import (
    nazioni_blp,
    regioni_blp,
    province_blp,
    comuni_geo_blp,
)
from .modules.entities.indirizzo_geografico import geografico_blp
from .modules.entities.comuni_routes import comuni_blp

# Import Builder Models (Archetype, Component, Block)
from .modules.builder.models import (
    Archetype,
    Component,
    Block,
    BlockRelationship,
    create_system_archetypes,
)

# Import Marketplace Models
from .marketplace.models import (
    Category,
    BlockListing,
    Review,
    PaymentTransaction,
    Author,
    create_default_categories,
)

# Import Builder API
from .modules.builder.api import blp as builder_api_blp

# Import Marketplace API
from .marketplace.api import blp as marketplace_api_blp

# Import AI Assistant API
from .modules.ai.rest_api import blp as ai_bp
from .modules.ai.api.capabilities_api import blp as capabilities_bp

# Import Relationship Manager API
from .modules.relationship_manager.routes import relmgr_blp as relationship_manager_bp

# Import Logistics API
from .modules.logistics.api import logistics_blp

# Import Visual Builder API
from .modules.system_tools.api.visual_builder_api import blp as visual_builder_bp

# Import Template API & Wizard API
from .modules.system_tools.api.templates_api import blp as template_bp
from .modules.wizard.api import blp as wizard_bp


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

        # Nome unico: Classe + Modulo (es. AuthResponse_auth), truncate to avoid exceeding the limit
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
    CORS(
        app,
        resources={
            r"/*": {
                "origins": [
                    "http://localhost:5173",
                    "http://127.0.0.1:5173",
                    "http://0.0.0.0:5173",
                ],
                "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
                "allow_headers": [
                    "Content-Type",
                    "Authorization",
                    "X-Requested-With",
                    "X-Tenant-ID",
                ],
                "expose_headers": [
                    "X-Total-Count",
                    "X-Pages",
                    "X-Current-Page",
                    "X-Per-Page",
                    "Content-Range",
                ],
                "supports_credentials": True,
            }
        },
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
    from .modules.sales.listeners import register_sales_event_listeners

    register_read_model_handlers(event_bus)
    register_sales_event_listeners(event_bus)

    from backend.modules.outbox.application.consumers import register_core_consumers

    register_core_consumers(event_bus)

    from backend.modules.outbox.cli import register_outbox_cli

    register_outbox_cli(app)

    container.register("event_bus", lambda: event_bus, singleton=True)
    container.register("db", lambda: db, singleton=True)

    plugin_manager = create_plugin_manager(app=app, api=api, container=container)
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
            TestSuite,
            TestCase,
            TestExecution,
            ModuleStatusHistory,
        )

        db.create_all()

        # Add missing columns to existing tables using a cross-compatible way (SQLAlchemy inspector)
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

    # --- Initialize Middleware ---
    rate_limit_middleware(app)

    # --- Initialize Multi-tenant Filters ---
    TenantQueryFilter.init_app(app)
    SoftDeleteFilter.init_app(app)

    # --- Initialize Tenant Middleware ---
    TenantMiddleware.init_app(app)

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

    babel = Babel(app, locale_selector=get_locale)

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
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
    @app.errorhandler(Exception)
    def handle_exception(e):
        # Pass through HTTP errors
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
        return jsonify({"message": "Internal Server Error", "error": str(e)}), 500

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

    # Module APIs
    api.register_blueprint(
        users_bp, url_prefix=f"{API_V1_PREFIX}/users", name="api_users"
    )
    api.register_blueprint(
        projects_bp, url_prefix=f"{API_V1_PREFIX}/projects", name="api_projects"
    )
    api.register_blueprint(accounting_bp, url_prefix=f"{API_V1_PREFIX}/accounting")
    api.register_blueprint(hr_bp, url_prefix=f"{API_V1_PREFIX}/hr")
    api.register_blueprint(
        builder_bp, url_prefix=f"{API_V1_PREFIX}/builder", name="api_builder"
    )
    api.register_blueprint(
        builder_init_bp, url_prefix=f"{API_V1_PREFIX}", name="api_builder_init"
    )
    api.register_blueprint(ai_bp, url_prefix=f"{API_V1_PREFIX}/ai", name="api_ai")
    api.register_blueprint(capabilities_bp, name="api_capabilities")
    api.register_blueprint(
        products_api_bp, url_prefix=f"{API_V1_PREFIX}/products", name="api_products"
    )
    api.register_blueprint(
        sales_api_bp, url_prefix=f"{API_V1_PREFIX}/sales", name="api_sales"
    )
    api.register_blueprint(
        tax_api_bp, url_prefix=f"{API_V1_PREFIX}/tax-rates", name="api_tax"
    )
    api.register_blueprint(product_categories_bp)
    api.register_blueprint(uom_api_bp)
    api.register_blueprint(pricing_api_bp)
    api.register_blueprint(invoicing_api_bp)
    api.register_blueprint(inventory_management_bp)
    api.register_blueprint(inventory_bp)
    api.register_blueprint(goods_receipt_bp)
    api.register_blueprint(maturities_bp)
    api.register_blueprint(crm_bp)
    api.register_blueprint(contracts_bp)
    api.register_blueprint(manufacturing_bp)
    api.register_blueprint(project_management_bp)
    api.register_blueprint(report_designer_bp)
    api.register_blueprint(vat_bp)
    api.register_blueprint(riba_bp)
    api.register_blueprint(lot_bp)
    api.register_blueprint(purchase_requests_bp)
    api.register_blueprint(purchase_returns_bp)
    api.register_blueprint(mrp_bp)
# Register Fattura Elettronica blueprint
    api.register_blueprint(fattura_elettronica_bp)
    api.register_blueprint(
        purchases_bp, url_prefix=f"{API_V1_PREFIX}/purchases", name="api_purchases"
    )

    # Feature APIs
    api.register_blueprint(dashboard_bp, url_prefix=f"{API_V1_PREFIX}/dashboards")
    api.register_blueprint(analytics_bp, url_prefix=f"{API_V1_PREFIX}/analytics")
    api.register_blueprint(dynamic_api_bp)
    api.register_blueprint(webhooks_bp, url_prefix=f"{API_V1_PREFIX}/webhooks")
    api.register_blueprint(workflows_bp, url_prefix=f"{API_V1_PREFIX}/workflows")
    api.register_blueprint(
        visual_builder_bp, url_prefix=f"{API_V1_PREFIX}/visual-builder"
    )
    api.register_blueprint(template_bp, url_prefix=f"{API_V1_PREFIX}/templates")
    api.register_blueprint(wizard_bp)

    # Marketplace
    api.register_blueprint(
        builder_api_blp,
        url_prefix=f"{API_V1_PREFIX}/marketplace/builder",
        name="api_marketplace_builder",
    )
    api.register_blueprint(
        marketplace_api_blp,
        url_prefix=f"{API_V1_PREFIX}/marketplace",
        name="api_marketplace",
    )

    # Vision Entities (Archetypes)
    api.register_blueprint(soggetto_blp, url_prefix=f"{API_V1_PREFIX}")
    api.register_blueprint(ruolo_blp, url_prefix=f"{API_V1_PREFIX}")
    api.register_blueprint(indirizzo_blp, url_prefix=f"{API_V1_PREFIX}")
    api.register_blueprint(contatto_blp, url_prefix=f"{API_V1_PREFIX}")
    api.register_blueprint(geografico_blp, url_prefix=f"{API_V1_PREFIX}")
    api.register_blueprint(comuni_blp, url_prefix=f"{API_V1_PREFIX}")
    api.register_blueprint(vie_blp)

    # Geografia module
    api.register_blueprint(nazioni_blp, url_prefix=f"{API_V1_PREFIX}")
    api.register_blueprint(regioni_blp, url_prefix=f"{API_V1_PREFIX}")
    api.register_blueprint(province_blp, url_prefix=f"{API_V1_PREFIX}")
    api.register_blueprint(comuni_geo_blp, url_prefix=f"{API_V1_PREFIX}")

    # Relationship Manager
    api.register_blueprint(relationship_manager_bp, url_prefix=f"{API_V1_PREFIX}")

    # Logistics
    api.register_blueprint(logistics_blp)

    # --- Plugins loaded via create_plugin_manager in app initialization ---
    return app
