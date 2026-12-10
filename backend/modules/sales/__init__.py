"""
Sales Service Package - Modular sales order management service.

Usage:
    from backend.modules.sales import execute

    # Create an order
    result = execute({
        "command": "CreateSalesOrder",
        "tenant_id": 1,
        "number": "ORD-001",
        "customer_id": 1,
        "lines": [
            {"product_id": 1, "quantity": 2, "unit_price": 50.00}
        ]
    })

    # List orders
    result = execute({
        "command": "ListSalesOrders",
        "tenant_id": 1
    })

Architecture:
    ├── api.py              # Main entry point (execute function)
    ├── container.py        # Dependency injection
    ├── domain/             # Domain models and events
    │   ├── models.py       # SalesOrder, SalesOrderLine
    │   └── events.py       # Domain events
    ├── application/        # Commands and handlers
    │   ├── commands/       # Command classes
    │   └── handlers.py     # Handler implementations
    └── infrastructure/     # External dependencies
        └── repository.py    # SQLAlchemy repository
"""

from importlib import import_module


_EXPORT_MODULES = {
    "SalesService": ".service_api",
    "execute": ".service_api",
    "register_sales_service": ".container",
    "get_sales_service": ".container",
}

__version__ = "1.0.0"
__all__ = list(_EXPORT_MODULES)


def __getattr__(name):
    module_name = _EXPORT_MODULES.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(import_module(module_name, __name__), name)
    globals()[name] = value
    return value
