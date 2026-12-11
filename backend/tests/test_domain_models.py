"""Characterization tests for the pure domain models and events.

These tests keep the domain layer independent from the web/database stack and
guard the behaviour that application handlers rely on.
"""

import ast
from datetime import date
from pathlib import Path

from backend.modules.invoicing.domain import SalesInvoice as ExportedSalesInvoice
from backend.modules.invoicing.domain import SalesInvoiceLine as ExportedSalesInvoiceLine
from backend.modules.invoicing.domain.models import SalesInvoice, SalesInvoiceLine
from backend.modules.products.domain.events import (
    ProductCreatedEvent,
    ProductDeletedEvent,
    ProductLowStockEvent,
    ProductStockChangedEvent,
    ProductUpdatedEvent,
)
from backend.modules.products.domain.models import Product, ProductList
from backend.modules.purchases.domain.events import (
    PurchaseOrderCancelledEvent,
    PurchaseOrderConfirmedEvent,
    PurchaseOrderCreatedEvent,
    PurchaseOrderDeletedEvent,
    PurchaseOrderReceivedEvent,
    PurchaseOrderUpdatedEvent,
)
from backend.modules.purchases.domain.models import PurchaseOrder, PurchaseOrderLine
from backend.modules.sales.domain import (
    OrderConfirmedEvent,
    SalesOrder,
    SalesOrderCancelledEvent,
    SalesOrderConfirmedEvent,
    SalesOrderCreatedEvent,
    SalesOrderDeletedEvent,
    SalesOrderLine,
    SalesOrderList,
    SalesOrderUpdatedEvent,
)
from backend.modules.tax.domain.events import (
    TaxRateCreatedEvent,
    TaxRateDeletedEvent,
    TaxRateUpdatedEvent,
)
from backend.modules.tax.domain.models import TaxRate, TaxRateList


def test_sales_order_line_calculates_discount_and_round_trips():
    line = SalesOrderLine(quantity=2.0, unit_price=10.0, discount_percent=25.0)

    assert line.calculate_total() == 15.0
    assert line.to_dict()["total_price"] == 15.0

    restored = SalesOrderLine.from_dict(
        {"quantity": 2.0, "unit_price": 10.0, "discount_percent": 25.0}
    )
    assert restored.total_price == 15.0


def test_sales_order_validates_and_serializes():
    order = SalesOrder(number="SO-1", customer_id=5, lines=[SalesOrderLine(quantity=1, unit_price=9)])
    assert order.validate() == (True, [])
    assert order.calculate_total() == 9.0
    assert order.to_dict()["lines"][0]["total_price"] == 9.0

    invalid = SalesOrder()
    assert invalid.validate()[0] is False
    assert {error for error in invalid.validate()[1]} >= {
        "Order number is required",
        "Customer is required",
    }


def test_sales_order_parses_dates_from_payload():
    order = SalesOrder.from_dict(
        {
            "number": "SO-2",
            "customer_id": 1,
            "date": "2026-01-02",
            "expiry_date": "2026-02-03",
            "lines": [{"quantity": 2, "unit_price": 3}],
        }
    )

    assert order.date == date(2026, 1, 2)
    assert order.expiry_date == date(2026, 2, 3)
    assert order.total_amount == 0.0
    assert order.to_dict()["date"] == "2026-01-02"


def test_sales_order_list_pages():
    result = SalesOrderList(items=[SalesOrder(number="S1")], total=21, per_page=10)
    payload = result.to_dict()
    assert payload["pages"] == 3
    assert SalesOrderList(total=0, per_page=0).to_dict()["pages"] == 0


def test_sales_events_carry_envelopes():
    created = SalesOrderCreatedEvent(7, {"number": "SO-7", "customer_id": 3}, 9)
    updated = SalesOrderUpdatedEvent(7, {"status": "draft"}, {"status": "confirmed"}, 9)
    confirmed = SalesOrderConfirmedEvent(7, {"number": "SO-7", "total_amount": 12}, 9)
    order_confirmed = OrderConfirmedEvent(7, {"customer_id": 3, "lines": []}, 9)
    cancelled = SalesOrderCancelledEvent(7, {"number": "SO-7"}, 9)
    deleted = SalesOrderDeletedEvent(7, {"number": "SO-7"}, 9)

    assert created.event_type == "sales_order.created"
    assert created.payload["tenant_id"] == 9
    assert updated.payload["new_status"] == "confirmed"
    assert confirmed.payload["order_number"] == "SO-7"
    assert order_confirmed.event_type == "order.confirmed"
    assert cancelled.event_type == "sales_order.cancelled"
    assert deleted.event_type == "sales_order.deleted"


def test_purchase_order_line_and_order_totals():
    line = PurchaseOrderLine(quantity=2, unit_price=10, discount_percent=10)
    assert line.calculate_total() == 18.0
    assert line.to_dict()["total_price"] == 18.0

    order = PurchaseOrder(
        number="PO-1",
        supplier_id=2,
        landing_costs=3,
        lines=[PurchaseOrderLine(quantity=2, unit_price=10)],
    )
    assert order.calculate_total() == 23.0
    assert order.validate() == (True, [])
    assert PurchaseOrder().validate()[0] is False


def test_purchase_order_parses_dates_and_round_trips():
    order = PurchaseOrder.from_dict(
        {
            "number": "PO-2",
            "supplier_id": 1,
            "date": "2026-03-04",
            "expected_date": "2026-04-05",
            "lines": [{"quantity": 1, "unit_price": 2}],
        }
    )

    assert order.date == date(2026, 3, 4)
    assert order.expected_date == date(2026, 4, 5)
    assert order.to_dict()["date"] == "2026-03-04"
    assert (
        PurchaseOrderLine.from_dict(
            {"expected_delivery_date": "2026-05-06"}
        ).expected_delivery_date
        == date(2026, 5, 6)
    )


def test_purchase_events_carry_payloads():
    events = [
        PurchaseOrderCreatedEvent(1, {"number": "PO-1", "supplier_id": 2}, 3),
        PurchaseOrderUpdatedEvent(1, {"status": "draft"}, {"status": "confirmed"}, 3),
        PurchaseOrderConfirmedEvent(1, {"number": "PO-1", "total_amount": 10}, 3),
        PurchaseOrderReceivedEvent(1, {"number": "PO-1", "total_amount": 10}, 3),
        PurchaseOrderDeletedEvent(1, {"number": "PO-1"}, 3),
        PurchaseOrderCancelledEvent(1, {"number": "PO-1"}, 3),
    ]

    assert [event.event_type for event in events] == [
        "purchase_order.created",
        "purchase_order.updated",
        "purchase_order.confirmed",
        "purchase_order.received",
        "purchase_order.deleted",
        "purchase_order.cancelled",
    ]
    assert all(event.payload["tenant_id"] == 3 for event in events)


def test_sales_invoice_totals_and_round_trip():
    line = SalesInvoiceLine(quantity=2, unit_price=100, discount_percent=10, tax_percent=22)
    assert line.calculate_total() == 219.6
    assert line.to_dict()["total"] == 219.6

    invoice = SalesInvoice(lines=[line])
    assert round(invoice.calculate_totals(), 2) == 219.6
    payload = invoice.to_dict()
    assert payload["total"] == 219.6
    assert payload["lines"][0]["total"] == 219.6

    restored = SalesInvoice.from_dict(
        {
            "invoice_number": "INV-1",
            "date": str(date(2026, 6, 7)),
            "lines": [{"quantity": 1, "unit_price": 50, "tax_percent": 10}],
        }
    )
    assert restored.lines[0].total == 0.0
    assert restored.to_dict()["lines"][0]["unit_price"] == 50


def test_invoicing_domain_package_exports_models():
    assert ExportedSalesInvoice is SalesInvoice
    assert ExportedSalesInvoiceLine is SalesInvoiceLine


def test_tax_rate_validation_and_serialization():
    rate = TaxRate(
        code="IVA22",
        name="IVA 22%",
        rate=22,
        valid_from=date(2026, 1, 1),
        valid_to=date(2026, 12, 31),
    )
    assert rate.validate() == []
    assert rate.to_dict()["valid_from"] == "2026-01-01"

    invalid = TaxRate(code="", name="", rate=-1, valid_from=date(2026, 2, 1), valid_to=date(2026, 1, 1))
    errors = invalid.validate()
    assert "code is required" in errors
    assert "name is required" in errors
    assert "rate must be >= 0" in errors
    assert "valid_from must be before valid_to" in errors

    restored = TaxRate.from_dict({"code": "X", "name": "Y", "valid_from": "2026-01-01"})
    assert restored.valid_from == date(2026, 1, 1)


def test_tax_rate_list_and_events():
    items = TaxRateList(items=[TaxRate(code="X", name="Y")], total=1)
    assert items.total == 1
    assert items.items[0].code == "X"
    assert items.page == 1
    assert items.per_page == 20

    events = [
        TaxRateCreatedEvent(1, {"code": "X"}, 2),
        TaxRateUpdatedEvent(1, {"rate": 10}, {"rate": 22}, 2),
        TaxRateDeletedEvent(1, {"code": "X"}, 2),
    ]
    assert [event.event_type for event in events] == [
        "tax_rate.created",
        "tax_rate.updated",
        "tax_rate.deleted",
    ]


def test_product_validation_and_serialization():
    product = Product(name="Widget", code="W-1", unit_price=10, current_stock=2)
    assert product.validate() == (True, [])
    assert product.to_dict()["name"] == "Widget"

    invalid = Product(name=" ", code=" ", unit_price=-1, current_stock=-2)
    assert invalid.validate()[0] is False

    restored = Product.from_dict({"name": "Other", "code": "O-1", "unit_price": 5})
    assert restored.name == "Other"
    assert ProductList(items=[restored], total=1).to_dict()["pages"] == 1


def test_product_events_carry_payloads():
    events = [
        ProductCreatedEvent(1, {"name": "Widget", "code": "W-1"}, 2),
        ProductUpdatedEvent(1, {"stock": 1}, {"stock": 2}, 2),
        ProductDeletedEvent(1, {"name": "Widget", "code": "W-1"}, 2),
        ProductStockChangedEvent(1, 2.0, 5.0, "sale", 2),
        ProductLowStockEvent(1, 1.0, 3.0, 2),
    ]

    assert [event.event_type for event in events] == [
        "product.created",
        "product.updated",
        "product.deleted",
        "product.stock_changed",
        "product.low_stock",
    ]
    assert events[0].payload["product_code"] == "W-1"
    assert events[3].payload["change"] == 3.0
    assert events[4].payload["reorder_level"] == 3.0
    assert all(event.payload["tenant_id"] == 2 for event in events)


def test_domain_models_do_not_import_frameworks():
    modules_root = Path(__file__).resolve().parents[1] / "modules"
    forbidden = {"flask", "sqlalchemy", "redis"}

    domain_files = list(modules_root.glob("*/domain/**/*.py"))
    assert domain_files

    for path in domain_files:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            names: list[str] = []
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            assert all(
                name.split(".")[0] not in forbidden for name in names
            ), f"{path} importa un framework"
