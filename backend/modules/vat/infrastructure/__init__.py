"""Persistence adapters owned by the vat module."""

from .models import (
    IntrastatDeclaration,
    VatLiquidation,
    VatRegisterEntry,
)

__all__ = [
    "VatRegisterEntry",
    "VatLiquidation",
    "IntrastatDeclaration",
]
