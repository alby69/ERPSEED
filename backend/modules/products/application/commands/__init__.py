"""
Product Commands - Command classes for Products Service.

These commands represent intentions to perform actions on products.
They are simple data classes used by the command handlers.
"""
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from backend.core import capability
from backend.shared.commands import (
    Command,
    CreateCommand,
    DeleteCommand,
    QueryCommand,
    UpdateCommand,
)


@capability(
    name="create_product",
    description="Create a new product in the catalog.",
    agent="InventoryAgent"
)
@dataclass
class CreateProductCommand(CreateCommand):
    """Command to create a new product."""

    name: str = ""
    code: str = ""
    description: str = ""
    unit_price: float = 0.0
    category: str = ""
    sku: str = ""
    barcode: str = ""
    is_active: bool = True
    track_inventory: bool = False
    current_stock: float = 0.0
    reorder_level: float = 0.0
    unit_of_measure: str = "pcs"
    weight: float | None = None
    dimensions: str | None = None

    def to_payload(self) -> dict[str, Any]:
        """Extract product data as payload."""
        return {
            "name": self.name,
            "code": self.code,
            "description": self.description,
            "unit_price": self.unit_price,
            "category": self.category,
            "sku": self.sku,
            "barcode": self.barcode,
            "is_active": self.is_active,
            "track_inventory": self.track_inventory,
            "current_stock": self.current_stock,
            "reorder_level": self.reorder_level,
            "unit_of_measure": self.unit_of_measure,
            "weight": self.weight,
            "dimensions": self.dimensions,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CreateProductCommand":
        """Create command from dictionary."""
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            name=data.get("name", ""),
            code=data.get("code", ""),
            description=data.get("description", ""),
            unit_price=data.get("unit_price", 0.0),
            category=data.get("category", ""),
            sku=data.get("sku", ""),
            barcode=data.get("barcode", ""),
            is_active=data.get("is_active", True),
            track_inventory=data.get("track_inventory", False),
            current_stock=data.get("current_stock", 0.0),
            reorder_level=data.get("reorder_level", 0.0),
            unit_of_measure=data.get("unit_of_measure", "pcs"),
            weight=data.get("weight"),
            dimensions=data.get("dimensions"),
        )


@dataclass
class UpdateProductCommand(UpdateCommand):
    """Command to update an existing product."""

    name: str | None = None
    code: str | None = None
    description: str | None = None
    unit_price: float | None = None
    category: str | None = None
    sku: str | None = None
    barcode: str | None = None
    is_active: bool | None = None
    track_inventory: bool | None = None
    current_stock: float | None = None
    reorder_level: float | None = None
    unit_of_measure: str | None = None
    weight: float | None = None
    dimensions: str | None = None

    def to_payload(self) -> dict[str, Any]:
        """Extract non-None fields as payload."""
        payload = {}
        for field_name in ["name", "code", "description", "unit_price", "category",
                          "sku", "barcode", "is_active", "track_inventory",
                          "current_stock", "reorder_level", "unit_of_measure",
                          "weight", "dimensions"]:
            value = getattr(self, field_name, None)
            if value is not None:
                payload[field_name] = value
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "UpdateProductCommand":
        """Create command from dictionary."""
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            entity_id=data.get("entity_id", data.get("id", 0)),
            name=data.get("name"),
            code=data.get("code"),
            description=data.get("description"),
            unit_price=data.get("unit_price"),
            category=data.get("category"),
            sku=data.get("sku"),
            barcode=data.get("barcode"),
            is_active=data.get("is_active"),
            track_inventory=data.get("track_inventory"),
            current_stock=data.get("current_stock"),
            reorder_level=data.get("reorder_level"),
            unit_of_measure=data.get("unit_of_measure"),
            weight=data.get("weight"),
            dimensions=data.get("dimensions"),
        )


@dataclass
class DeleteProductCommand(DeleteCommand):
    """Command to delete a product."""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DeleteProductCommand":
        """Create command from dictionary."""
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            entity_id=data.get("entity_id", data.get("id", 0)),
        )


@dataclass
class GetProductCommand(QueryCommand):
    """Command to get a single product by ID."""

    entity_id: int = 0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GetProductCommand":
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            entity_id=data.get("entity_id", data.get("id", 0)),
        )


@dataclass
class ListProductsCommand(QueryCommand):
    """Command to list products with filtering and pagination."""

    search: str = ""
    category: str = ""
    is_active: bool | None = None
    min_price: float | None = None
    max_price: float | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ListProductsCommand":
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            filters=data.get("filters", {}),
            pagination=data.get("pagination", {}),
            sorting=data.get("sorting", {}),
            search=data.get("search", ""),
            category=data.get("category", ""),
            is_active=data.get("is_active"),
            min_price=data.get("min_price"),
            max_price=data.get("max_price"),
        )


@capability(
    name="update_product_stock",
    description="Update the stock levels for a specific product.",
    agent="InventoryAgent"
)
@dataclass
class UpdateStockCommand(Command):
    """Command to update product stock."""

    product_id: int = 0
    new_stock: float = 0.0
    reason: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "UpdateStockCommand":
        return cls(
            tenant_id=data.get("tenant_id"),
            userId=data.get("userId"),
            metadata=data.get("metadata", {}),
            product_id=data.get("product_id", 0),
            new_stock=data.get("new_stock", 0.0),
            reason=data.get("reason", "manual"),
        )
