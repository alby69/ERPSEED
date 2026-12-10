"""
Models package - Organized models for ERPSeed.
All application models are organized here with clear separation of concerns.

During the Phase 7.2 migration every model is defined by the module that owns it.
This package is a compatibility registry that re-exports them so existing
``from backend.models import X`` imports keep working.
"""
from backend.extensions import db

from backend.core.models.base import BaseModel
from backend.modules.users.infrastructure.models import User, UserRole
from backend.modules.projects.infrastructure.models import Project, project_members
from backend.modules.products.infrastructure.models import (
    Product,
    ProductCategory,
    ProductStockModel as ProductStock,
    StockValuationLayer,
)
from backend.modules.logistics.infrastructure.models import Incoterm, Carrier
from backend.modules.sales.infrastructure.models import SalesOrder, SalesOrderLine
from backend.modules.purchases.infrastructure.models import (
    PurchaseOrder,
    PurchaseOrderLine,
)
from backend.modules.ai.infrastructure.models import AIConversation
from backend.modules.analytics.infrastructure.models import ChartLibraryConfig
from backend.modules.tax.infrastructure.models import TaxRate
from backend.modules.uom.infrastructure.models import UnitOfMeasure
from backend.modules.pricing.infrastructure.models import PriceList, PriceListItem
from backend.modules.inventory.infrastructure.models import MovementReason
from backend.modules.goods_receipt.infrastructure.models import (
    GoodsReceipt,
    GoodsReceiptLine,
)
from backend.modules.purchase_returns.infrastructure.models import (
    PurchaseReturn,
    PurchaseReturnLine,
)
from backend.modules.maturities.infrastructure.models import Maturity
from backend.modules.crm.infrastructure.models import Lead, Opportunity
from backend.modules.contracts.infrastructure.models import Contract
from backend.modules.manufacturing.infrastructure.models import (
    BillOfMaterial,
    BOMLine,
    WorkCycle,
    WorkPhase,
    ProductionOrder,
    ProductionOrderMaterial,
)
from backend.modules.project_management.infrastructure.models import (
    BusinessProject,
    Timesheet,
    TimesheetLine,
)
from backend.modules.report_designer.infrastructure.models import (
    Report,
    ReportExecution,
)
from backend.modules.vat.infrastructure.models import (
    VatRegisterEntry,
    VatLiquidation,
    IntrastatDeclaration,
)
from backend.modules.riba.infrastructure.models import RiBa, RiBaItem
from backend.modules.lot.infrastructure.models import Lot, SerialNumber
from backend.modules.purchase_requests.infrastructure.models import (
    PurchaseRequest,
    PurchaseRequestLine,
    RFQ,
    RFQLine,
    SupplierQuotation,
    SupplierQuotationLine,
)
from backend.modules.mrp.infrastructure.models import MRPRun, MRPSuggestion

from backend.modules.accounting.infrastructure.models import Invoice

from backend.modules.builder.infrastructure.models import (
    SysModel,
    SysField,
    SysView,
    SysComponent,
    SysAction,
    SysChart,
    SysDashboard,
    SysModelVersion,
    SysReadModel,
)

from backend.core.models import Tenant, TenantMember, AuditLog
from backend.modules.entities.soggetto import Soggetto

__all__ = [
    "db",
    "BaseModel",
    "User",
    "Project",
    "project_members",
    "Product",
    "ProductCategory",
    "ProductStock",
    "StockValuationLayer",
    "Incoterm",
    "Carrier",
    "SalesOrder",
    "SalesOrderLine",
    "PurchaseOrder",
    "PurchaseOrderLine",
    "AIConversation",
    "ChartLibraryConfig",
    "UserRole",
    "SysModel",
    "SysField",
    "SysView",
    "SysComponent",
    "SysAction",
    "SysChart",
    "SysDashboard",
    "SysModelVersion",
    "SysReadModel",
    "AuditLog",
    "Tenant",
    "TenantMember",
    "Soggetto",
    "TaxRate",
    "UnitOfMeasure",
    "PriceList",
    "PriceListItem",
    "MovementReason",
    "GoodsReceipt",
    "GoodsReceiptLine",
    "Maturity",
    "Lead",
    "Opportunity",
    "Contract",
    "BillOfMaterial", "BOMLine", "WorkCycle", "WorkPhase", "ProductionOrder", "ProductionOrderMaterial",
    "BusinessProject", "Timesheet", "TimesheetLine",
    "Report", "ReportExecution",
    "VatRegisterEntry", "VatLiquidation", "IntrastatDeclaration",
    "RiBa", "RiBaItem",
    "Lot", "SerialNumber",
    "PurchaseRequest", "PurchaseRequestLine", "RFQ", "RFQLine", "SupplierQuotation", "SupplierQuotationLine",
    "MRPRun", "MRPSuggestion",
    "Invoice",
]
