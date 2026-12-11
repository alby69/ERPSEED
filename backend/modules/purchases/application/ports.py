"""Synchronous read-only ports published by the purchases module."""

from typing import Protocol


class SupplierReadPort(Protocol):
    """Check supplier existence without exposing supplier tables."""

    def supplier_exists(self, supplier_id: int, tenant_id: int) -> bool: ...
