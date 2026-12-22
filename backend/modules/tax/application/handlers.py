# mypy: disable-error-code="override,arg-type,index"
import logging

from backend.modules.outbox.application.service import get_outbox_service
from backend.shared.handlers import (
    CommandResult,
    CreateHandler,
    DeleteHandler,
    QueryHandler,
    UpdateHandler,
)

from ..domain.events import TaxRateCreatedEvent, TaxRateDeletedEvent, TaxRateUpdatedEvent
from ..domain.models import TaxRate
from ..infrastructure.repository import TaxRateRepository
from .commands import (
    CreateTaxRateCommand,
    DeleteTaxRateCommand,
    GetTaxRateQuery,
    ListTaxRatesQuery,
    UpdateTaxRateCommand,
)

logger = logging.getLogger(__name__)


def _commit_with_events(handler, *events_with_aggregate):
    """Stage events in the current transaction, commit once, relay."""
    for event, aggregate in events_with_aggregate:
        handler.outbox.record(event, aggregate)
    handler.repository.db.session.commit()
    handler.outbox.publish_pending()


class CreateTaxRateHandler(CreateHandler):
    def __init__(self, repository: TaxRateRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus
        self.outbox = outbox or get_outbox_service()

    def handle(self, command: CreateTaxRateCommand) -> CommandResult:
        tax_rate = TaxRate.from_dict(command.to_payload())
        errors = tax_rate.validate()
        if errors:
            return CommandResult(success=False, errors=errors)

        existing = self.repository.find_by_code(command.code, command.tenant_id)
        if existing:
            return CommandResult(success=False, errors=[f"Tax rate with code '{command.code}' already exists"])

        try:
            created = self.repository.create(
                {**tax_rate.to_dict(), "tenant_id": command.tenant_id},
                commit=False,
            )
            event = TaxRateCreatedEvent(created["id"], created, command.tenant_id)
            _commit_with_events(self, (event, "tax_rate"))

            return CommandResult(success=True, data=created)
        except Exception as e:
            self.repository.db.session.rollback()
            logger.error(f"Error creating tax rate: {e}")
            return CommandResult(success=False, errors=[f"Failed to create tax rate: {str(e)}"])


class UpdateTaxRateHandler(UpdateHandler):
    def __init__(self, repository: TaxRateRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus
        self.outbox = outbox or get_outbox_service()

    def handle(self, command: UpdateTaxRateCommand) -> CommandResult:
        existing = self.repository.find_by_id(command.entity_id, command.tenant_id)
        if not existing:
            return CommandResult(success=False, errors=["Tax rate not found"])

        if command.code and command.code != existing["code"]:
            duplicate = self.repository.find_by_code(command.code, command.tenant_id)
            if duplicate and duplicate["id"] != command.entity_id:
                return CommandResult(success=False, errors=[f"Tax rate with code '{command.code}' already exists"])

        try:
            result = self.repository.update(command.entity_id, command.tenant_id, command.to_payload(), commit=False)
            event = TaxRateUpdatedEvent(command.entity_id, result["old"], result["new"], command.tenant_id)
            _commit_with_events(self, (event, "tax_rate"))

            return CommandResult(success=True, data=result["new"])
        except Exception as e:
            self.repository.db.session.rollback()
            logger.error(f"Error updating tax rate: {e}")
            return CommandResult(success=False, errors=[f"Failed to update tax rate: {str(e)}"])


class DeleteTaxRateHandler(DeleteHandler):
    def __init__(self, repository: TaxRateRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus
        self.outbox = outbox or get_outbox_service()

    def handle(self, command: DeleteTaxRateCommand) -> CommandResult:
        existing = self.repository.find_by_id(command.entity_id, command.tenant_id)
        if not existing:
            return CommandResult(success=False, errors=["Tax rate not found"])

        try:
            result = self.repository.delete(command.entity_id, command.tenant_id, commit=False)
            event = TaxRateDeletedEvent(command.entity_id, result, command.tenant_id)
            _commit_with_events(self, (event, "tax_rate"))

            return CommandResult(success=True, data={"message": "Tax rate deleted"})
        except Exception as e:
            self.repository.db.session.rollback()
            logger.error(f"Error deleting tax rate: {e}")
            return CommandResult(success=False, errors=[f"Failed to delete tax rate: {str(e)}"])


class GetTaxRateHandler(QueryHandler):
    def __init__(self, repository: TaxRateRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus

    def handle(self, query: GetTaxRateQuery) -> CommandResult:
        tax_rate = self.repository.find_by_id(query.entity_id, query.tenant_id)
        if not tax_rate:
            return CommandResult(success=False, errors=["Tax rate not found"])
        return CommandResult(success=True, data=tax_rate)


class ListTaxRatesHandler(QueryHandler):
    def __init__(self, repository: TaxRateRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus

    def handle(self, query: ListTaxRatesQuery) -> CommandResult:
        result = self.repository.find_all(
            tenant_id=query.tenant_id,
            search=query.search,
            is_active=query.is_active,
            page=query.page,
            per_page=query.per_page,
        )
        return CommandResult(success=True, data=result)
