"""
Container - Dependency Injection for Products Service.

Each module should expose a single register(context) function
that composes the service wiring in app/.
"""
from backend.core.container import get_module_container as get_container
from backend.modules.products.infrastructure.repository import ProductRepository
from backend.modules.products.service_api import ProductService


def register(container=None):
    """Registra i servizi del modulo products nel contenitore specificato."""
    if container is None:
        container = get_container()

    container.register('products_repository', lambda: ProductRepository(), singleton=True)
    container.register('products_service', lambda: ProductService(
        repository=container.get('products_repository'),
        event_bus=container.get('event_bus') if container._providers.get('event_bus') else None
    ), singleton=True)

    return container


def get_products_service():
    container = get_container()
    return container.get('products_service')


def get_products_repository():
    container = get_container()
    return container.get('products_repository')