"""Compatibility exports for riba models during the module migration."""

from backend.modules.riba.infrastructure.models import (
    RiBa,
    RiBaItem,
)

__all__ = [
    "RiBa",
    "RiBaItem",
]
