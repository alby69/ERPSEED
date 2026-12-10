"""Compatibility exports for sales models during the module migration."""

from backend.modules.sales.infrastructure.models import SalesOrder, SalesOrderLine

__all__ = ["SalesOrder", "SalesOrderLine"]
