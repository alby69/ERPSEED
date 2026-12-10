"""Compatibility exports for goods receipt models during the module migration."""

from backend.modules.goods_receipt.infrastructure.models import (
    GoodsReceipt,
    GoodsReceiptLine,
)

__all__ = ["GoodsReceipt", "GoodsReceiptLine"]
