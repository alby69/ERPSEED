# mypy: disable-error-code="attr-defined"
import logging
from typing import Any

from backend.extensions import db

from .application.commands import (
    CreateTaxRateCommand,
    DeleteTaxRateCommand,
    GetTaxRateQuery,
    ListTaxRatesQuery,
    UpdateTaxRateCommand,
)
from .application.handlers import (
    CreateTaxRateHandler,
    DeleteTaxRateHandler,
    GetTaxRateHandler,
    ListTaxRatesHandler,
    UpdateTaxRateHandler,
)
from .infrastructure.repository import TaxRateRepository

logger = logging.getLogger(__name__)

COMMAND_HANDLERS = {
    "CreateTaxRate": ("create", CreateTaxRateHandler, CreateTaxRateCommand),
    "UpdateTaxRate": ("update", UpdateTaxRateHandler, UpdateTaxRateCommand),
    "DeleteTaxRate": ("delete", DeleteTaxRateHandler, DeleteTaxRateCommand),
    "GetTaxRate": ("get", GetTaxRateHandler, GetTaxRateQuery),
    "ListTaxRates": ("list", ListTaxRatesHandler, ListTaxRatesQuery),
}


class TaxService:
    def __init__(self, repository: TaxRateRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus
        self._outbox = outbox

    @property
    def outbox(self):
        if self._outbox is None:
            from backend.modules.outbox.application.service import get_outbox_service

            self._outbox = get_outbox_service()
        return self._outbox

    def execute(self, command_data: dict[str, Any]) -> dict[str, Any]:
        command_name = command_data.get("command", "")
        if not command_name:
            return {"success": False, "error": "command is required"}

        handler_info = COMMAND_HANDLERS.get(command_name)
        if not handler_info:
            return {"success": False, "error": f"Unknown command: {command_name}"}

        command_type, handler_cls, command_cls = handler_info
        command = command_cls.from_dict(command_data)
        command.tenant_id = command_data.get("tenant_id")

        handler = handler_cls(repository=self.repository, event_bus=self.event_bus, outbox=self.outbox)
        result = handler.handle(command)

        return result.to_dict()


_service_instance = None


def get_tax_service():
    global _service_instance
    if _service_instance is None:
        from backend.modules.outbox.application.service import get_outbox_service

        _service_instance = TaxService(
            repository=TaxRateRepository(db=db), outbox=get_outbox_service()
        )
    return _service_instance


def execute(command_data: dict[str, Any]) -> dict[str, Any]:
    return get_tax_service().execute(command_data)
