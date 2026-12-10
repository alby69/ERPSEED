"""Outbox migration for products and purchases."""

from backend.extensions import db
from backend.modules.entities.soggetto import Soggetto
from backend.modules.outbox.infrastructure.models import OutboxEvent
from backend.modules.products.infrastructure.models import Product
from backend.modules.products.service_api import ProductService
from backend.modules.purchases.infrastructure.models import PurchaseOrder
from backend.modules.purchases.service_api import PurchaseService


def test_product_create_writes_state_and_outbox_atomically(app):
    service = ProductService()
    result = service.execute(
        {"command": "CreateProduct", "tenant_id": 1, "name": "Product A", "code": "P-OUTBOX"}
    )

    assert result["success"], result
    product_id = result["data"]["id"]
    assert Product.query.get(product_id).code == "P-OUTBOX"

    events = OutboxEvent.query.filter_by(aggregate="product").all()
    created = [e for e in events if e.event_type == "product.created"]
    assert len(created) == 1
    assert created[0].payload["product_id"] == product_id
    assert created[0].payload["tenant_id"] == 1
    assert created[0].published_at is not None


def test_product_stock_update_emits_stock_and_low_stock_events(app):
    service = ProductService()
    created = service.execute(
        {
            "command": "CreateProduct",
            "tenant_id": 1,
            "name": "Low",
            "code": "P-LOW",
            "track_inventory": True,
            "current_stock": 10,
            "reorder_level": 5,
        }
    )
    assert created["success"], created
    product_id = created["data"]["id"]

    updated = service.execute(
        {"command": "UpdateStock", "tenant_id": 1, "product_id": product_id, "new_stock": 1}
    )

    assert updated["success"], updated
    event_types = {e.event_type for e in OutboxEvent.query.filter_by(aggregate="product").all()}
    assert "product.stock_changed" in event_types
    assert "product.low_stock" in event_types


def test_product_create_rolls_back_state_when_event_record_fails(app, monkeypatch):
    from backend.modules.outbox.application.service import get_outbox_service

    service = ProductService()

    def fail_record(event, aggregate):
        raise RuntimeError("outbox failed")

    monkeypatch.setattr(get_outbox_service(), "record", fail_record)

    result = service.execute(
        {"command": "CreateProduct", "tenant_id": 1, "name": "Ghost", "code": "P-GHOST"}
    )

    assert not result["success"]
    assert Product.query.filter_by(code="P-GHOST").count() == 0
    db.session.rollback()


def test_purchase_order_flow_writes_outbox_for_every_write(app):
    db.session.add(Soggetto(tenant_id=1, nome="Fornitore", ragione_sociale="Fornitore SRL"))
    db.session.commit()

    service = PurchaseService()
    created = service.execute(
        {
            "command": "CreatePurchaseOrder",
            "tenant_id": 1,
            "number": "PO-OUTBOX-1",
            "supplier_id": 1,
            "lines": [{"product_id": 1, "quantity": 1, "unit_price": 10}],
        }
    )
    assert created["success"], created
    order_id = created["data"]["id"]
    assert PurchaseOrder.query.get(order_id).status == "draft"

    confirmed = service.execute(
        {"command": "ConfirmPurchaseOrder", "tenant_id": 1, "entity_id": order_id}
    )
    assert confirmed["success"], confirmed
    assert PurchaseOrder.query.get(order_id).status == "confirmed"

    event_types = {e.event_type for e in OutboxEvent.query.filter_by(aggregate="purchase_order").all()}
    assert "purchase_order.created" in event_types
    assert "purchase_order.confirmed" in event_types
    assert all(
        e.published_at is not None
        for e in OutboxEvent.query.filter_by(aggregate="purchase_order").all()
    )


def test_purchase_delete_emits_deleted_event(app):
    db.session.add(Soggetto(tenant_id=1, nome="Fornitore", ragione_sociale="Fornitore SRL"))
    db.session.commit()

    service = PurchaseService()
    created = service.execute(
        {"command": "CreatePurchaseOrder", "tenant_id": 1, "number": "PO-DEL", "supplier_id": 1}
    )
    order_id = created["data"]["id"]

    deleted = service.execute(
        {"command": "DeletePurchaseOrder", "tenant_id": 1, "entity_id": order_id}
    )
    assert deleted["success"], deleted

    event_types = {e.event_type for e in OutboxEvent.query.filter_by(aggregate="purchase_order").all()}
    assert "purchase_order.deleted" in event_types


def test_purchase_create_rolls_back_state_when_event_record_fails(app, monkeypatch):
    db.session.add(Soggetto(tenant_id=1, nome="Fornitore", ragione_sociale="Fornitore SRL"))
    db.session.commit()

    from backend.modules.outbox.application.service import get_outbox_service

    service = PurchaseService()

    def fail_record(event, aggregate):
        raise RuntimeError("outbox failed")

    monkeypatch.setattr(get_outbox_service(), "record", fail_record)

    result = service.execute(
        {"command": "CreatePurchaseOrder", "tenant_id": 1, "number": "PO-GHOST", "supplier_id": 1}
    )

    assert not result["success"]
    assert PurchaseOrder.query.filter_by(number="PO-GHOST").count() == 0
    db.session.rollback()
