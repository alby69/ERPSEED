"""
Container - Dependency Injection for Tax Service.

Each module should expose a single register(context) function
that composes the service wiring in app/.
"""
from backend.core.container import get_module_container as get_container
from backend.modules.tax.infrastructure.repository import TaxRateRepository
from backend.modules.tax.service_api import TaxService
from backend.modules.outbox.application.service import get_outbox_service


def register(container=None):
    """Registra i servizi del modulo tax nel contenitore specificato."""
    if container is None:
        container = get_container()

    container.register('tax_repository', lambda: TaxRateRepository(), singleton=True)
    container.register('tax_service', lambda: TaxService(
        repository=container.get('tax_repository'),
        event_bus=container.get('event_bus') if container._providers.get('event_bus') else None,
        outbox=get_outbox_service(),
    ), singleton=True)

    return container


def get_tax_service():
    container = get_container()
    return container.get('tax_service')


def get_tax_repository():
    container = get_container()
    return container.get('tax_repository')