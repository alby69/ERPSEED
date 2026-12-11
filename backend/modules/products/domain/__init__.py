"""
Domain Package - Contains domain models and events for Products Service.
"""

from .events import (
    ProductCreatedEvent,
    ProductDeletedEvent,
    ProductLowStockEvent,
    ProductStockChangedEvent,
    ProductUpdatedEvent,
)
from .models import Product, ProductList

__all__ = [
    "Product",
    "ProductList",
    "ProductCreatedEvent",
    "ProductUpdatedEvent",
    "ProductDeletedEvent",
    "ProductStockChangedEvent",
    "ProductLowStockEvent",
]
