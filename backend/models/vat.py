"""Compatibility exports for vat models during the module migration."""

from backend.modules.vat.infrastructure.models import (
    VatRegisterEntry,
    VatLiquidation,
    IntrastatDeclaration,
)

__all__ = [
    "VatRegisterEntry",
    "VatLiquidation",
    "IntrastatDeclaration",
]
