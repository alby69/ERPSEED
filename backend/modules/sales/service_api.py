# mypy: disable-error-code="assignment,var-annotated,operator,misc,attr-defined"
"""
Sales Service API - Main entry point for Sales Service.
"""
import logging
from typing import Any

from backend.modules.sales.application.commands import (
    CancelSalesOrderCommand,
    ConfirmSalesOrderCommand,
    CreateSalesOrderCommand,
    DeleteSalesOrderCommand,
    GetSalesOrderCommand,
    ListSalesOrdersCommand,
    UpdateSalesOrderCommand,
)
from backend.modules.sales.application.handlers import (
    CancelSalesOrderHandler,
    ConfirmSalesOrderHandler,
    CreateSalesOrderHandler,
    DeleteSalesOrderHandler,
    GetSalesOrderHandler,
    ListSalesOrdersHandler,
    UpdateSalesOrderHandler,
)
from backend.modules.sales.infrastructure.repository import SalesOrderRepository
from backend.shared.events.event_bus import EventBus, get_event_bus
from backend.shared.handlers import CommandResult

logger = logging.getLogger(__name__)


class SalesService:
    """Main service class for Sales Orders."""

    COMMAND_HANDLERS = {
        "CreateSalesOrder": CreateSalesOrderHandler,
        "UpdateSalesOrder": UpdateSalesOrderHandler,
        "DeleteSalesOrder": DeleteSalesOrderHandler,
        "ConfirmSalesOrder": ConfirmSalesOrderHandler,
        "CancelSalesOrder": CancelSalesOrderHandler,
        "GetSalesOrder": GetSalesOrderHandler,
        "ListSalesOrders": ListSalesOrdersHandler,
    }

    def __init__(self, repository: SalesOrderRepository = None, event_bus: EventBus = None, customer_reader=None):
        self._repository = repository
        self._event_bus = event_bus
        self._customer_reader = customer_reader
        self._handlers = {}

    @property
    def repository(self) -> SalesOrderRepository:
        if self._repository is None:
            from backend.extensions import db
            self._repository = SalesOrderRepository(db)
        return self._repository

    @property
    def event_bus(self) -> EventBus | None:
        if self._event_bus is None:
            try:
                self._event_bus = get_event_bus()
            except Exception as e:
                logger.warning(f"Could not initialize EventBus: {e}")
        return self._event_bus

    @property
    def outbox(self):
        from backend.modules.outbox.application.service import get_outbox_service

        return get_outbox_service()

    @property
    def customer_reader(self):
        if self._customer_reader is None:
            from backend.modules.sales.infrastructure.customer import SoggettoCustomerReader

            self._customer_reader = SoggettoCustomerReader()
        return self._customer_reader

    def _get_handler(self, command_name: str):
        if command_name not in self._handlers:
            handler_class = self.COMMAND_HANDLERS.get(command_name)
            if not handler_class:
                return None

            handler_kwargs = {
                "repository": self.repository,
                "event_bus": self.event_bus,
                "outbox": self.outbox,
            }
            if handler_class is CreateSalesOrderHandler:
                handler_kwargs["customer_reader"] = self.customer_reader
            self._handlers[command_name] = handler_class(**handler_kwargs)
        return self._handlers[command_name]

    def execute(self, command_data: dict[str, Any]) -> dict[str, Any]:
        """Execute a command and return result."""
        command_name = command_data.get("command")

        if not command_name:
            return CommandResult.error("Command name is required").to_dict()

        handler = self._get_handler(command_name)
        if not handler:
            return CommandResult.error(f"Unknown command: {command_name}").to_dict()

        command = self._parse_command(command_name, command_data)
        if isinstance(command, CommandResult):
            return command.to_dict()

        try:
            result = handler.handle(command)
            return result.to_dict()
        except Exception as e:
            logger.error(f"Error executing command {command_name}: {e}", exc_info=True)
            return CommandResult.error(f"Internal error: {str(e)}").to_dict()

    def _parse_command(self, command_name: str, data: dict[str, Any]):
        """Parse command data into command object."""
        command_classes = {
            "CreateSalesOrder": CreateSalesOrderCommand,
            "UpdateSalesOrder": UpdateSalesOrderCommand,
            "DeleteSalesOrder": DeleteSalesOrderCommand,
            "ConfirmSalesOrder": ConfirmSalesOrderCommand,
            "CancelSalesOrder": CancelSalesOrderCommand,
            "GetSalesOrder": GetSalesOrderCommand,
            "ListSalesOrders": ListSalesOrdersCommand,
        }

        command_class = command_classes.get(command_name)
        if not command_class:
            return CommandResult.error(f"Unknown command: {command_name}")

        try:
            return command_class.from_dict(data)
        except Exception as e:
            logger.error(f"Error parsing command {command_name}: {e}")
            return CommandResult.error(f"Invalid command data: {str(e)}")

    def health_check(self) -> dict[str, Any]:
        try:
            return {"status": "healthy", "service": "sales_service", "version": "1.0.0"}
        except Exception as e:
            return {"status": "unhealthy", "service": "sales_service", "error": str(e)}


_service_instance = None

def get_sales_service() -> SalesService:
    global _service_instance
    if _service_instance is None:
        from backend.modules.sales.infrastructure.customer import SoggettoCustomerReader

        _service_instance = SalesService(customer_reader=SoggettoCustomerReader())
    return _service_instance


def execute(command_data: dict[str, Any]) -> dict[str, Any]:
    """Convenience function to execute a command."""
    service = get_sales_service()
    return service.execute(command_data)
