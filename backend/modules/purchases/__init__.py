"""
Purchases Service Package - Modular purchase order management service.

Usage:
    from backend.modules.purchases import execute

    # Create an order
    result = execute({
        "command": "CreatePurchaseOrder",
        "tenant_id": 1,
        "number": "PO-001",
        "supplier_id": 1,
        "lines": [{"product_id": 1, "quantity": 10, "unit_price": 25.00}]
    })

    # List orders
    result = execute({
        "command": "ListPurchaseOrders",
        "tenant_id": 1
    })

Architecture:
    ├── api.py              # Main entry point (execute function)
    ├── container.py        # Dependency injection
    ├── domain/            # Domain models and events
    ├── application/       # Commands and handlers
    └── infrastructure/    # Repository implementations
"""

from importlib import import_module


_EXPORT_MODULES = {
    "PurchaseService": ".service_api",
    "execute": ".service_api",
    "get_purchase_service": ".service_api",
    "register_purchases_service": ".container",
    "get_purchases_service": ".container",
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
