"""
Sales Commands - Command classes for Sales Service.
"""
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from backend.core import capability
from backend.shared.commands import (
    Command,
    CreateCommand,
    DeleteCommand,
    QueryCommand,
    UpdateCommand,
)


@capability(
    name="create_sales_order",
    description="Create a new sales order with lines for a customer.",
    agent="SalesAgent"
)
@dataclass
class CreateSalesOrderCommand(CreateCommand):
    """Command to create a sales order."""

    number: str = ""
    date: str = ""
    customer_id: int = 0
    type: str = "order"
    expiry_date: str = ""
    notes: str = ""
    lines: list[dict[str, Any]] = field(default_factory=list)

    def to_payload(self) -> dict[str, Any]:
        return {
            "number": self.number,
            "date": self.date,
            "customer_id": self.customer_id,
            "type": self.type,
            "expiry_date": self.expiry_date,
            "notes": self.notes,
            "lines": self.lines,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CreateSalesOrderCommand":
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            number=data.get("number", ""),
            date=data.get("date", ""),
            customer_id=data.get("customer_id", 0),
            type=data.get("type", "order"),
            expiry_date=data.get("expiry_date", ""),
            notes=data.get("notes", ""),
            lines=data.get("lines", []),
        )


@dataclass
class UpdateSalesOrderCommand(UpdateCommand):
    """Command to update a sales order."""

    number: str | None = None
    date: str | None = None
    customer_id: int | None = None
    status: str | None = None
    notes: str | None = None

    def to_payload(self) -> dict[str, Any]:
        payload = {}
        for field_name in ["number", "date", "customer_id", "status", "notes"]:
            value = getattr(self, field_name, None)
            if value is not None:
                payload[field_name] = value
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "UpdateSalesOrderCommand":
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            entity_id=data.get("entity_id", data.get("id", 0)),
            number=data.get("number"),
            date=data.get("date"),
            customer_id=data.get("customer_id"),
            status=data.get("status"),
            notes=data.get("notes"),
        )


@dataclass
class DeleteSalesOrderCommand(DeleteCommand):
    """Command to delete a sales order."""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DeleteSalesOrderCommand":
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            entity_id=data.get("entity_id", data.get("id", 0)),
        )


@capability(
    name="confirm_sales_order",
    description="Confirm a draft sales order, moving it to the next stage.",
    agent="SalesAgent"
)
@dataclass
class ConfirmSalesOrderCommand(Command):
    """Command to confirm a sales order."""

    entity_id: int = 0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ConfirmSalesOrderCommand":
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            entity_id=data.get("entity_id", data.get("id", 0)),
        )


@dataclass
class CancelSalesOrderCommand(Command):
    """Command to cancel a sales order."""

    entity_id: int = 0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CancelSalesOrderCommand":
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            entity_id=data.get("entity_id", data.get("id", 0)),
        )


@dataclass
class GetSalesOrderCommand(QueryCommand):
    """Command to get a single sales order."""

    entity_id: int = 0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GetSalesOrderCommand":
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            entity_id=data.get("entity_id", data.get("id", 0)),
        )


@dataclass
class ListSalesOrdersCommand(QueryCommand):
    """Command to list sales orders."""

    search: str = ""
    status: str = ""
    customer_id: int | None = None
    order_type: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ListSalesOrdersCommand":
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            filters=data.get("filters", {}),
            pagination=data.get("pagination", {}),
            sorting=data.get("sorting", {}),
            search=data.get("search", ""),
            status=data.get("status", ""),
            customer_id=data.get("customer_id"),
            order_type=data.get("order_type", ""),
        )
