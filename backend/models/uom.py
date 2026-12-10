"""Compatibility exports for uom models during the module migration."""

from backend.modules.uom.infrastructure.models import (
    UnitOfMeasure,
)

__all__ = [
    "UnitOfMeasure",
]
