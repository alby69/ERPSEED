"""Synchronous read-only ports published by the sales module."""

from typing import Protocol, runtime_checkable


@runtime_checkable
class CustomerReadPort(Protocol):
    """Check customer existence without exposing customer tables."""

    def customer_exists(self, customer_id: int, tenant_id: int) -> bool: ...
