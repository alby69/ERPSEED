"""
Application Package - Contains commands, queries and handlers.
"""

from .commands import (
    CreateProductCommand,
    DeleteProductCommand,
    GetProductCommand,
    ListProductsCommand,
    UpdateProductCommand,
    UpdateStockCommand,
)
from .handlers import (
    CreateProductHandler,
    DeleteProductHandler,
    GetProductHandler,
    ListProductsHandler,
    UpdateProductHandler,
    UpdateStockHandler,
)

__all__ = [
    "CreateProductCommand",
    "UpdateProductCommand",
    "DeleteProductCommand",
    "ListProductsCommand",
    "GetProductCommand",
    "UpdateStockCommand",
    "CreateProductHandler",
    "UpdateProductHandler",
    "DeleteProductHandler",
    "GetProductHandler",
    "ListProductsHandler",
    "UpdateStockHandler",
]
