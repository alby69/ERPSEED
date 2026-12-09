"""Compatibility exports for inventory models moved to the standard module."""

from backend.modules.inventory.infrastructure.models import (
    InventoryCount,
    InventoryCountLine,
    InventoryLocation,
    ProductStock,
    StockMovement,
)

__all__ = [
    "InventoryLocation",
    "ProductStock",
    "StockMovement",
    "InventoryCount",
    "InventoryCountLine",
]
