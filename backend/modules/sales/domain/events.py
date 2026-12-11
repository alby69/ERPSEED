"""
Domain Events for Sales Service.
"""
from dataclasses import dataclass
from typing import Any

from backend.shared.events.event import DomainEvent


@dataclass
class SalesOrderCreatedEvent(DomainEvent):
    def __init__(self, order_id: int, order_data: dict[str, Any], tenant_id: int):
        super().__init__(
            event_type="sales_order.created",
            payload={
                "order_id": order_id,
                "order_number": order_data.get("number"),
                "customer_id": order_data.get("customer_id"),
                "total_amount": order_data.get("total_amount"),
                "tenant_id": tenant_id,
            }
        )


@dataclass
class SalesOrderUpdatedEvent(DomainEvent):
    def __init__(self, order_id: int, old_data: dict[str, Any], new_data: dict[str, Any], tenant_id: int):
        super().__init__(
            event_type="sales_order.updated",
            payload={
                "order_id": order_id,
                "old_status": old_data.get("status"),
                "new_status": new_data.get("status"),
                "tenant_id": tenant_id,
            }
        )


@dataclass
class SalesOrderConfirmedEvent(DomainEvent):
    def __init__(self, order_id: int, order_data: dict[str, Any], tenant_id: int):
        super().__init__(
            event_type="sales_order.confirmed",
            payload={
                "order_id": order_id,
                "order_number": order_data.get("number"),
                "total_amount": order_data.get("total_amount"),
                "tenant_id": tenant_id,
            }
        )


@dataclass
class OrderConfirmedEvent(DomainEvent):
    def __init__(self, order_id: int, order_data: dict[str, Any], tenant_id: int):
        super().__init__(
            event_type="order.confirmed",
            payload={
                "order_id": order_id,
                "customer_id": order_data.get("customer_id"),
                "lines": order_data.get("lines", []),
                "tenant_id": tenant_id,
            }
        )


@dataclass
class SalesOrderCancelledEvent(DomainEvent):
    def __init__(self, order_id: int, order_data: dict[str, Any], tenant_id: int):
        super().__init__(
            event_type="sales_order.cancelled",
            payload={
                "order_id": order_id,
                "order_number": order_data.get("number"),
                "tenant_id": tenant_id,
            }
        )


@dataclass
class SalesOrderDeletedEvent(DomainEvent):
    def __init__(self, order_id: int, order_data: dict[str, Any], tenant_id: int):
        super().__init__(
            event_type="sales_order.deleted",
            payload={
                "order_id": order_id,
                "order_number": order_data.get("number"),
                "tenant_id": tenant_id,
            }
        )
