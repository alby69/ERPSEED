"""Compatibility exports for logistics models during the module migration."""

from backend.modules.logistics.infrastructure.models import (
    Incoterm,
    Carrier,
)

__all__ = [
    "Incoterm",
    "Carrier",
]
