"""
Container - Dependency Injection for Invoicing Service.

Each module should expose a single register(context) function
that composes the service wiring in app/.
"""
from backend.core.container import get_module_container as get_container
from backend.modules.invoicing.infrastructure.repository import InvoiceRepository
from backend.modules.invoicing.service_api import InvoicingService


def register(container=None):
    """Registra i servizi del modulo invoicing nel contenitore specificato."""
    if container is None:
        container = get_container()

    container.register("invoice_repository", lambda: InvoiceRepository(), singleton=True)
    container.register("invoicing_service", lambda: InvoicingService(
        repository=container.get("invoice_repository"),
    ), singleton=True)

    return container


def get_invoicing_service():
    container = get_container()
    return container.get("invoicing_service")