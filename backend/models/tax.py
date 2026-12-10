"""Compatibility exports for tax models during the module migration."""

from backend.modules.tax.infrastructure.models import (
    TaxRate,
)

__all__ = [
    "TaxRate",
]
