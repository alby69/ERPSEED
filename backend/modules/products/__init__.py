"""
Products Service Package - Modular product management service.

This service follows the Command Handler pattern and provides a JSON-based API
for all product operations. It is fully testable and can be used from CLI,
frontend, or other services.

Usage:
    from backend.modules.products import execute

    # Create a product
    result = execute({
        "command": "CreateProduct",
        "tenant_id": 1,
        "name": "My Product",
        "code": "PROD-001",
        "unit_price": 100.00
    })

    # List products
    result = execute({
        "command": "ListProducts",
        "tenant_id": 1
    })

Architecture:
    ├── container.py        # Dependency injection
    ├── domain/             # Domain models and events
    ├── application/        # Commands and handlers
    ├── api/                # Flask endpoints
    └── infrastructure/     # SQLAlchemy repository and models
"""

from importlib import import_module


_EXPORT_MODULES = {
    "ProductService": ".service_api",
    "execute": ".service_api",
    "get_product_service": ".service_api",
    "register_products_service": ".container",
    "get_products_service": ".container",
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
