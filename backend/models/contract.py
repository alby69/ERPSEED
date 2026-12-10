"""Compatibility exports for contract models during the module migration."""

from backend.modules.contracts.infrastructure.models import (
    Contract,
)

__all__ = [
    "Contract",
]
