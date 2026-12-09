"""Compatibility exports for product models during the module migration."""

from backend.modules.products.infrastructure.models import (
    Product,
    ProductCategory,
    ProductStockModel,
    StockValuationLayer,
)

__all__ = [
    "Product",
    "ProductCategory",
    "ProductStockModel",
    "StockValuationLayer",
]
