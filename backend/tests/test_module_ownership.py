"""Module ownership tests for the Phase 7.2 model migration.

Models must be defined by the module that owns them. The legacy
``backend.models`` package only re-exports them so existing imports keep
working while the migration is in progress.
"""

from backend.models import SalesOrder as LegacySalesOrder
from backend.models import SalesOrderLine as LegacySalesOrderLine
from backend.models import PurchaseOrder as LegacyPurchaseOrder
from backend.models import PurchaseOrderLine as LegacyPurchaseOrderLine
from backend.models import Invoice as LegacyInvoice
from backend.models import Maturity as LegacyMaturity
from backend.models import GoodsReceipt as LegacyGoodsReceipt
from backend.models import GoodsReceiptLine as LegacyGoodsReceiptLine
from backend.models import Lot as LegacyLot
from backend.models import SerialNumber as LegacySerialNumber
from backend.models import BillOfMaterial as LegacyBillOfMaterial
from backend.models import ProductionOrder as LegacyProductionOrder
from backend.models import MRPRun as LegacyMRPRun
from backend.models import MRPSuggestion as LegacyMRPSuggestion
from backend.modules.accounting.infrastructure.models import Invoice, InvoiceLine
from backend.modules.goods_receipt.infrastructure.models import (
    GoodsReceipt,
    GoodsReceiptLine,
)
from backend.modules.lot.infrastructure.models import Lot, SerialNumber
from backend.modules.manufacturing.infrastructure.models import (
    BOMLine,
    BillOfMaterial,
    ProductionOrder,
    ProductionOrderMaterial,
    WorkCycle,
    WorkPhase,
)
from backend.modules.maturities.infrastructure.models import Maturity
from backend.modules.mrp.infrastructure.models import MRPRun, MRPSuggestion
from backend.modules.purchases.infrastructure.models import (
    PurchaseOrder,
    PurchaseOrderLine,
)
from backend.modules.sales.infrastructure.models import SalesOrder, SalesOrderLine
import backend.plugins.accounting.models as accounting_plugin_models


def test_sales_models_are_owned_by_sales_module():
    assert SalesOrder.__module__ == "backend.modules.sales.infrastructure.models"
    assert SalesOrderLine.__module__ == "backend.modules.sales.infrastructure.models"


def test_purchase_models_are_owned_by_purchases_module():
    assert (
        PurchaseOrder.__module__
        == "backend.modules.purchases.infrastructure.models"
    )
    assert (
        PurchaseOrderLine.__module__
        == "backend.modules.purchases.infrastructure.models"
    )


def test_legacy_paths_re_export_the_owned_classes():
    assert LegacySalesOrder is SalesOrder
    assert LegacySalesOrderLine is SalesOrderLine
    assert LegacyPurchaseOrder is PurchaseOrder
    assert LegacyPurchaseOrderLine is PurchaseOrderLine
    assert LegacyInvoice is Invoice


def test_accounting_models_are_owned_by_accounting_module():
    assert Invoice.__module__ == "backend.modules.accounting.infrastructure.models"
    assert InvoiceLine.__module__ == "backend.modules.accounting.infrastructure.models"
    assert accounting_plugin_models.Invoice is Invoice
    assert accounting_plugin_models.InvoiceLine is InvoiceLine


def test_maturity_model_is_owned_by_maturities_module():
    assert Maturity.__module__ == "backend.modules.maturities.infrastructure.models"
    assert LegacyMaturity is Maturity


def test_goods_receipt_models_are_owned_by_goods_receipt_module():
    assert (
        GoodsReceipt.__module__
        == "backend.modules.goods_receipt.infrastructure.models"
    )
    assert (
        GoodsReceiptLine.__module__
        == "backend.modules.goods_receipt.infrastructure.models"
    )
    assert LegacyGoodsReceipt is GoodsReceipt
    assert LegacyGoodsReceiptLine is GoodsReceiptLine


def test_lot_models_are_owned_by_lot_module():
    assert Lot.__module__ == "backend.modules.lot.infrastructure.models"
    assert SerialNumber.__module__ == "backend.modules.lot.infrastructure.models"
    assert LegacyLot is Lot
    assert LegacySerialNumber is SerialNumber


def test_manufacturing_models_are_owned_by_manufacturing_module():
    for model in (
        BillOfMaterial,
        BOMLine,
        WorkCycle,
        WorkPhase,
        ProductionOrder,
        ProductionOrderMaterial,
    ):
        assert model.__module__ == "backend.modules.manufacturing.infrastructure.models"
    assert LegacyBillOfMaterial is BillOfMaterial
    assert LegacyProductionOrder is ProductionOrder


def test_mrp_models_are_owned_by_mrp_module():
    assert MRPRun.__module__ == "backend.modules.mrp.infrastructure.models"
    assert MRPSuggestion.__module__ == "backend.modules.mrp.infrastructure.models"
    assert LegacyMRPRun is MRPRun
    assert LegacyMRPSuggestion is MRPSuggestion


MIGRATED_MODELS = {
    # users
    "User": ("backend.modules.users.infrastructure.models", "users"),
    "UserRole": ("backend.modules.users.infrastructure.models", "user_roles"),
    # projects / ai / analytics
    "Project": ("backend.modules.projects.infrastructure.models", "projects"),
    "AIConversation": (
        "backend.modules.ai.infrastructure.models",
        "ai_conversations",
    ),
    "ChartLibraryConfig": (
        "backend.modules.analytics.infrastructure.models",
        "chart_library_config",
    ),
    # contracts / crm / logistics
    "Contract": ("backend.modules.contracts.infrastructure.models", "contracts"),
    "Lead": ("backend.modules.crm.infrastructure.models", "crm_leads"),
    "Opportunity": ("backend.modules.crm.infrastructure.models", "crm_opportunities"),
    "Incoterm": ("backend.modules.logistics.infrastructure.models", "incoterms"),
    "Carrier": ("backend.modules.logistics.infrastructure.models", "carriers"),
    # inventory / pricing
    "MovementReason": (
        "backend.modules.inventory.infrastructure.models",
        "movement_reasons",
    ),
    "PriceList": ("backend.modules.pricing.infrastructure.models", "price_lists"),
    "PriceListItem": (
        "backend.modules.pricing.infrastructure.models",
        "price_list_items",
    ),
    # project management
    "BusinessProject": (
        "backend.modules.project_management.infrastructure.models",
        "business_projects",
    ),
    "Timesheet": (
        "backend.modules.project_management.infrastructure.models",
        "timesheets",
    ),
    "TimesheetLine": (
        "backend.modules.project_management.infrastructure.models",
        "timesheet_lines",
    ),
    # purchase requests / returns
    "PurchaseRequest": (
        "backend.modules.purchase_requests.infrastructure.models",
        "purchase_requests",
    ),
    "PurchaseRequestLine": (
        "backend.modules.purchase_requests.infrastructure.models",
        "purchase_request_lines",
    ),
    "RFQ": ("backend.modules.purchase_requests.infrastructure.models", "rfqs"),
    "RFQLine": ("backend.modules.purchase_requests.infrastructure.models", "rfq_lines"),
    "SupplierQuotation": (
        "backend.modules.purchase_requests.infrastructure.models",
        "supplier_quotations",
    ),
    "SupplierQuotationLine": (
        "backend.modules.purchase_requests.infrastructure.models",
        "supplier_quotation_lines",
    ),
    "PurchaseReturn": (
        "backend.modules.purchase_returns.infrastructure.models",
        "purchase_returns",
    ),
    "PurchaseReturnLine": (
        "backend.modules.purchase_returns.infrastructure.models",
        "purchase_return_lines",
    ),
    # reporting / riba
    "Report": ("backend.modules.report_designer.infrastructure.models", "reports"),
    "ReportExecution": (
        "backend.modules.report_designer.infrastructure.models",
        "report_executions",
    ),
    "RiBa": ("backend.modules.riba.infrastructure.models", "riba_batches"),
    "RiBaItem": ("backend.modules.riba.infrastructure.models", "riba_items"),
    # tax / uom / vat
    "TaxRate": ("backend.modules.tax.infrastructure.models", "tax_rates"),
    "UnitOfMeasure": (
        "backend.modules.uom.infrastructure.models",
        "units_of_measure",
    ),
    "VatRegisterEntry": (
        "backend.modules.vat.infrastructure.models",
        "vat_register_entries",
    ),
    "VatLiquidation": (
        "backend.modules.vat.infrastructure.models",
        "vat_liquidations",
    ),
    "IntrastatDeclaration": (
        "backend.modules.vat.infrastructure.models",
        "intrastat_declarations",
    ),
    # builder metadata
    "SysModel": ("backend.modules.builder.infrastructure.models", "sys_models"),
    "SysField": ("backend.modules.builder.infrastructure.models", "sys_fields"),
    "SysView": ("backend.modules.builder.infrastructure.models", "sys_views"),
    "SysComponent": (
        "backend.modules.builder.infrastructure.models",
        "sys_components",
    ),
    "SysAction": ("backend.modules.builder.infrastructure.models", "sys_actions"),
    "SysChart": ("backend.modules.builder.infrastructure.models", "sys_charts"),
    "SysDashboard": (
        "backend.modules.builder.infrastructure.models",
        "sys_dashboards",
    ),
    "SysModelVersion": (
        "backend.modules.builder.infrastructure.models",
        "sys_model_versions",
    ),
    "SysReadModel": (
        "backend.modules.builder.infrastructure.models",
        "sys_read_models",
    ),
    # automation
    "Workflow": ("backend.modules.automation.infrastructure.models", "workflows"),
    "WorkflowStep": (
        "backend.modules.automation.infrastructure.models",
        "workflow_steps",
    ),
    "WorkflowExecution": (
        "backend.modules.automation.infrastructure.models",
        "workflow_executions",
    ),
    "WorkflowLog": (
        "backend.modules.automation.infrastructure.models",
        "workflow_logs",
    ),
    "ScheduledTask": (
        "backend.modules.automation.infrastructure.models",
        "scheduled_tasks",
    ),
    "WebhookEndpoint": (
        "backend.modules.automation.infrastructure.models",
        "webhook_endpoints",
    ),
    "WebhookDelivery": (
        "backend.modules.automation.infrastructure.models",
        "webhook_deliveries",
    ),
}


def test_every_migrated_model_is_owned_by_its_module():
    import importlib

    import backend.models as legacy

    for name, (owner, table) in MIGRATED_MODELS.items():
        module = importlib.import_module(owner)
        model = getattr(module, name)
        assert model.__module__ == owner, f"{name} moved to {model.__module__}"
        assert model.__tablename__ == table, f"{name} table changed"
        # When the legacy package still re-exports it, it must be the same object.
        legacy_model = getattr(legacy, name, None)
        if legacy_model is not None:
            assert legacy_model is model


def test_webhook_event_constants_are_owned_by_automation():
    from backend.modules.automation.infrastructure.models import WebhookEvent

    assert WebhookEvent.__module__ == (
        "backend.modules.automation.infrastructure.models"
    )
    assert "user.created" in WebhookEvent.get_all_events()


def test_no_model_class_is_still_defined_in_legacy_package():
    import backend.models as legacy

    offenders = []
    for name in legacy.__all__:
        obj = getattr(legacy, name)
        owner = getattr(obj, "__module__", None)
        if owner and (owner == "backend.models" or owner.startswith("backend.models.")):
            offenders.append((name, owner))
    assert offenders == [], f"models still defined in backend.models: {offenders}"


def test_model_tables_are_unchanged():
    assert SalesOrder.__tablename__ == "sales_orders"
    assert SalesOrderLine.__tablename__ == "sales_order_lines"
    assert PurchaseOrder.__tablename__ == "purchase_orders"
    assert PurchaseOrderLine.__tablename__ == "purchase_order_lines"
    assert Invoice.__tablename__ == "invoices"
    assert InvoiceLine.__tablename__ == "invoice_lines"
    assert Maturity.__tablename__ == "maturities"
    assert GoodsReceipt.__tablename__ == "goods_receipts"
    assert GoodsReceiptLine.__tablename__ == "goods_receipt_lines"
    assert Lot.__tablename__ == "lots"
    assert SerialNumber.__tablename__ == "serial_numbers"
    assert BillOfMaterial.__tablename__ == "bom"
    assert ProductionOrder.__tablename__ == "production_orders"
    assert MRPRun.__tablename__ == "mrp_runs"
