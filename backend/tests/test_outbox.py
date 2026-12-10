"""Tests for the transactional outbox (SPEC-05)."""

from datetime import datetime, timezone

import pytest

from backend.extensions import db
from backend.kernel.event_bus import DomainEvent
from backend.modules.outbox.application.service import OutboxService
from backend.modules.outbox.infrastructure.models import OutboxEvent
from backend.modules.products.infrastructure.models import Product
from backend.shared.events.event_bus import get_event_bus, reset_event_bus


def _make_product(code: str) -> Product:
    return Product(tenant_id=1, name=f"Product {code}", code=code)


def test_event_is_committed_together_with_state(app):
    service = OutboxService()

    db.session.add(_make_product("OUTBOX-OK"))
    service.record(
        DomainEvent(
            event_type="product.created",
            payload={"product_code": "OUTBOX-OK"},
            tenant_id=1,
        ),
        aggregate="product",
    )
    db.session.commit()

    assert Product.query.filter_by(code="OUTBOX-OK").count() == 1
    row = OutboxEvent.query.one()
    assert row.aggregate == "product"
    assert row.event_type == "product.created"
    assert row.event_version == 1
    assert row.published_at is None


def test_rollback_discards_state_and_event(app):
    service = OutboxService()

    db.session.add(_make_product("OUTBOX-ROLLBACK"))
    service.record(
        DomainEvent(event_type="product.created", payload={}, tenant_id=1),
        aggregate="product",
    )
    db.session.rollback()

    assert Product.query.filter_by(code="OUTBOX-ROLLBACK").count() == 0
    assert OutboxEvent.query.count() == 0


def test_relay_publishes_and_marks_events(app):
    reset_event_bus()
    received = []

    def handler(event):
        received.append((event.event_type, event.event_id, event.version))

    get_event_bus().subscribe("product.created", handler)
    service = OutboxService()

    event = DomainEvent(
        event_type="product.created",
        payload={"product_code": "RELAY"},
        tenant_id=3,
        correlation_id="corr-1",
    )
    service.record(event, aggregate="product")
    db.session.commit()

    assert service.pending_count() == 1
    assert service.publish_pending() == 1

    assert received == [("product.created", event.event_id, 1)]
    row = OutboxEvent.query.one()
    assert row.published_at is not None
    assert row.correlation_id == "corr-1"

    # Already published: nothing to do on the next relay.
    assert service.publish_pending() == 0


def test_outbox_event_roundtrips_the_envelope(app):
    service = OutboxService()
    occurred_at = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
    event = DomainEvent(
        event_type="sales_order.confirmed",
        payload={"order_id": 42},
        tenant_id=9,
        version=2,
        occurred_at=occurred_at,
        correlation_id="corr",
        causation_id="cause",
        actor={"type": "user", "id": "7"},
    )
    service.record(event, aggregate="sales_order")
    db.session.commit()

    restored = OutboxEvent.query.one().to_domain_event()
    assert restored.event_id == event.event_id
    assert restored.event_type == event.event_type
    assert restored.version == 2
    assert restored.tenant_id == 9
    assert restored.payload == {"order_id": 42}
    assert restored.correlation_id == "corr"
    assert restored.causation_id == "cause"
    assert restored.actor == {"type": "user", "id": "7"}
    assert restored.occurred_at == occurred_at


def test_record_requires_an_aggregate(app):
    service = OutboxService()
    with pytest.raises(ValueError):
        service.record(DomainEvent(event_type="x", payload={}), aggregate="")


def test_record_falls_back_to_the_payload_tenant(app):
    service = OutboxService()
    service.record(
        DomainEvent(
            event_type="sales_order.confirmed",
            payload={"order_id": 7, "tenant_id": 11},
        ),
        aggregate="sales_order",
    )
    db.session.commit()

    assert OutboxEvent.query.one().tenant_id == 11


def test_sales_confirmation_goes_through_the_outbox(app):
    from backend.modules.entities.soggetto import Soggetto
    from backend.modules.sales.infrastructure.models import SalesOrder
    from backend.modules.sales.service_api import get_sales_service

    with app.app_context():
        db.session.add(Soggetto(tenant_id=1, nome="Mario", cognome="Rossi"))
        db.session.commit()

        published = []
        get_event_bus().subscribe(
            "sales_order.confirmed", lambda event: published.append(event.event_id)
        )

        service = get_sales_service()
        created = service.execute(
            {
                "command": "CreateSalesOrder",
                "tenant_id": 1,
                "number": "SO-OUTBOX-1",
                "customer_id": 1,
                "lines": [
                    {"product_id": 1, "quantity": 1, "unit_price": 10},
                ],
            }
        )
        assert created["success"], created
        order_id = created["data"]["id"]
        assert SalesOrder.query.get(order_id).status == "draft"

        confirmed = service.execute(
            {"command": "ConfirmSalesOrder", "tenant_id": 1, "entity_id": order_id}
        )
        assert confirmed["success"], confirmed
        assert SalesOrder.query.get(order_id).status == "confirmed"

        rows = OutboxEvent.query.filter_by(aggregate="sales_order").all()
        assert len(rows) == 3
        assert all(row.published_at is not None for row in rows)
        assert len(published) == 1
