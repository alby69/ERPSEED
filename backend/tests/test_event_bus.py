"""Tests for the single domain event bus and the versioned event envelope."""

from backend.core.event_bus import DomainEvent, EventBus, get_event_bus
from backend.kernel.event_bus import EventBus as KernelEventBus
from backend.modules.sales.listeners import register_sales_event_listeners
from backend.shared.events import DomainEvent as SharedDomainEvent
from backend.shared.events import get_event_bus as get_shared_event_bus
from backend.shared.events import reset_event_bus


def test_all_bus_modules_expose_the_same_implementation():
    assert EventBus is KernelEventBus
    assert SharedDomainEvent is DomainEvent


def test_get_event_bus_returns_one_process_wide_instance():
    reset_event_bus()
    assert get_event_bus() is get_shared_event_bus()
    assert get_event_bus() is get_event_bus()


def test_core_event_bus_publish_subscribe():
    bus = EventBus()
    received = []

    def sample_handler(event: DomainEvent):
        received.append(event.payload)

    bus.subscribe("order.confirmed", sample_handler)
    test_event = DomainEvent(
        event_type="order.confirmed", payload={"order_id": 101, "customer_id": 45}
    )
    bus.publish(test_event)

    assert len(received) == 1
    assert received[0]["order_id"] == 101


def test_event_envelope_has_version_and_metadata():
    event = DomainEvent(
        event_type="sales_order.confirmed",
        payload={"order_id": 1},
        tenant_id=7,
    )

    assert event.event_id
    assert event.version == 1
    assert event.tenant_id == 7
    assert event.occurred_at.tzinfo is not None
    envelope = event.as_dict()
    assert envelope["id"] == event.event_id
    assert envelope["type"] == "sales_order.confirmed"
    assert envelope["version"] == 1
    assert envelope["tenant_id"] == 7
    assert envelope["payload"] == {"order_id": 1}


def test_failing_handler_does_not_stop_other_handlers(caplog):
    bus = EventBus()
    calls = []

    def failing_handler(event):
        raise RuntimeError("boom")

    def healthy_handler(event):
        calls.append(event.event_type)

    bus.subscribe("record.created", failing_handler)
    bus.subscribe("record.created", healthy_handler)

    with caplog.at_level("ERROR"):
        bus.publish(DomainEvent(event_type="record.created", payload={}))

    assert calls == ["record.created"]
    assert "failing_handler" in caplog.text


def test_module_services_share_the_global_bus():
    from backend.modules.products.service_api import ProductService
    from backend.modules.purchases.service_api import PurchaseService
    from backend.modules.sales.service_api import SalesService

    reset_event_bus()

    assert ProductService().event_bus is get_event_bus()
    assert SalesService().event_bus is get_event_bus()
    assert PurchaseService().event_bus is get_event_bus()


def test_sales_event_listeners_integration():
    bus = EventBus()
    logs = []

    class MockInventoryListener:
        def __call__(self, event: DomainEvent):
            logs.append(f"inventory:{event.event_type}:{event.payload.get('order_id')}")

    class MockInvoicingListener:
        def __call__(self, event: DomainEvent):
            logs.append(f"invoicing:{event.event_type}:{event.payload.get('order_id')}")

    bus.subscribe("sales_order.confirmed", MockInventoryListener())
    bus.subscribe("order.confirmed", MockInventoryListener())
    bus.subscribe("sales_order.confirmed", MockInvoicingListener())
    bus.subscribe("order.confirmed", MockInvoicingListener())

    event1 = DomainEvent(
        event_type="sales_order.confirmed", payload={"order_id": 200, "tenant_id": 1}
    )
    event2 = DomainEvent(
        event_type="order.confirmed", payload={"order_id": 201, "tenant_id": 1}
    )

    bus.publish(event1)
    bus.publish(event2)

    assert "inventory:sales_order.confirmed:200" in logs
    assert "invoicing:sales_order.confirmed:200" in logs
    assert "inventory:order.confirmed:201" in logs
    assert "invoicing:order.confirmed:201" in logs


def test_registered_sales_listeners_receive_events_from_the_global_bus(app, caplog):
    reset_event_bus()
    bus = get_event_bus()
    register_sales_event_listeners(bus)

    with caplog.at_level("INFO"):
        bus.publish(
            DomainEvent(
                event_type="sales_order.confirmed",
                payload={"order_id": 300, "tenant_id": 1},
            )
        )

    assert "stock reservation for confirmed sales order ID=300" in caplog.text
    assert "draft invoice for confirmed sales order ID=300" in caplog.text
