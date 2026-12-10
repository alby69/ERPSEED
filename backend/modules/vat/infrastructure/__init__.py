"""Persistence adapters owned by the vat module."""

from .models import (
    VatRegisterEntry,
    VatLiquidation,
    IntrastatDeclaration,
)

__all__ = [
    "VatRegisterEntry",
    "VatLiquidation",
    "IntrastatDeclaration",
]
