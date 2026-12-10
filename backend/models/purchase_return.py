"""Compatibility exports for purchase_return models during the module migration."""

from backend.modules.purchase_returns.infrastructure.models import (
    PurchaseReturn,
    PurchaseReturnLine,
)

__all__ = [
    "PurchaseReturn",
    "PurchaseReturnLine",
]
