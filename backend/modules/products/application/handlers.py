# mypy: disable-error-code="operator,misc,arg-type,assignment,index"
"""
Product Command Handlers - Handle commands and return results.

Each handler processes a specific command type and returns a CommandResult.
Handlers are stateless and testable.
"""
import logging

from backend.modules.outbox.application.service import get_outbox_service
from backend.modules.products.application.commands import (
    CreateProductCommand,
    DeleteProductCommand,
    GetProductCommand,
    ListProductsCommand,
    UpdateProductCommand,
    UpdateStockCommand,
)
from backend.modules.products.domain import (
    Product,
    ProductCreatedEvent,
    ProductDeletedEvent,
    ProductLowStockEvent,
    ProductStockChangedEvent,
    ProductUpdatedEvent,
)
from backend.modules.products.infrastructure.repository import ProductRepository
from backend.shared.commands import Command
from backend.shared.handlers import (
    CommandHandler,
    CommandResult,
    CreateHandler,
    DeleteHandler,
    QueryHandler,
    UpdateHandler,
)

logger = logging.getLogger(__name__)


def _commit_with_events(handler, *events_with_aggregate):
    """Stage events in the current transaction, commit once, relay."""
    for event, aggregate in events_with_aggregate:
        handler.outbox.record(event, aggregate)
    handler.repository.db.session.commit()
    handler.outbox.publish_pending()


class CreateProductHandler(CreateHandler):
    """Handler for creating products."""

    def __init__(self, repository: ProductRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus
        self.outbox = outbox or get_outbox_service()

    @property
    def command_type(self) -> str:
        return "CreateProduct"

    def handle(self, command: Command) -> CommandResult:
        """Handle create product command."""
        if not isinstance(command, CreateProductCommand):
            return CommandResult.error(f"Invalid command type: {type(command)}")

        product = Product.from_dict(command.to_payload())
        product.tenant_id = command.tenant_id

        is_valid, errors = product.validate()
        if not is_valid:
            return CommandResult.error("Validation failed", errors)

        existing = self.repository.find_by_code(product.code, command.tenant_id)
        if existing:
            return CommandResult.error(f"Product with code '{product.code}' already exists")

        try:
            result = self.repository.create(product.to_dict(), commit=False)

            event = ProductCreatedEvent(
                product_id=result["id"],
                product_data=result,
                tenant_id=command.tenant_id
            )
            _commit_with_events(self, (event, "product"))

            return CommandResult.ok(result)
        except Exception as e:
            self.repository.db.session.rollback()
            logger.error(f"Error creating product: {e}")
            return CommandResult.error(f"Failed to create product: {str(e)}")


class UpdateProductHandler(UpdateHandler):
    """Handler for updating products."""

    def __init__(self, repository: ProductRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus
        self.outbox = outbox or get_outbox_service()

    @property
    def command_type(self) -> str:
        return "UpdateProduct"

    def handle(self, command: Command) -> CommandResult:
        """Handle update product command."""
        if not isinstance(command, UpdateProductCommand):
            return CommandResult.error(f"Invalid command type: {type(command)}")

        if not command.entity_id:
            return CommandResult.error("Product ID is required")

        existing = self.repository.find_by_id(command.entity_id, command.tenant_id)
        if not existing:
            return CommandResult.error(f"Product not found: {command.entity_id}")

        if command.code and command.code != existing["code"]:
            duplicate = self.repository.find_by_code(command.code, command.tenant_id)
            if duplicate:
                return CommandResult.error(f"Product with code '{command.code}' already exists")

        try:
            result = self.repository.update(
                command.entity_id,
                command.tenant_id,
                command.to_payload(),
                commit=False,
            )

            event = ProductUpdatedEvent(
                product_id=command.entity_id,
                old_data=result["old"],
                new_data=result["new"],
                tenant_id=command.tenant_id
            )
            _commit_with_events(self, (event, "product"))

            return CommandResult.ok(result["new"])
        except Exception as e:
            self.repository.db.session.rollback()
            logger.error(f"Error updating product: {e}")
            return CommandResult.error(f"Failed to update product: {str(e)}")


class DeleteProductHandler(DeleteHandler):
    """Handler for deleting products."""

    def __init__(self, repository: ProductRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus
        self.outbox = outbox or get_outbox_service()

    @property
    def command_type(self) -> str:
        return "DeleteProduct"

    def handle(self, command: Command) -> CommandResult:
        """Handle delete product command."""
        if not isinstance(command, DeleteProductCommand):
            return CommandResult.error(f"Invalid command type: {type(command)}")

        if not command.entity_id:
            return CommandResult.error("Product ID is required")

        existing = self.repository.find_by_id(command.entity_id, command.tenant_id)
        if not existing:
            return CommandResult.error(f"Product not found: {command.entity_id}")

        deps = self.repository.check_dependencies(command.entity_id, command.tenant_id)
        if deps.get("has_dependencies"):
            return CommandResult.error(
                "Cannot delete product with associated orders or stock records. Consider deactivating it instead."
            )

        try:
            result = self.repository.delete(command.entity_id, command.tenant_id, commit=False)

            event = ProductDeletedEvent(
                product_id=command.entity_id,
                product_data=result,
                tenant_id=command.tenant_id
            )
            _commit_with_events(self, (event, "product"))

            return CommandResult.ok({"deleted": True, "product_id": command.entity_id})
        except Exception as e:
            self.repository.db.session.rollback()
            logger.error(f"Error deleting product: {e}")
            return CommandResult.error(f"Failed to delete product: {str(e)}")


class GetProductHandler(QueryHandler):
    """Handler for getting a single product."""

    def __init__(self, repository: ProductRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus

    @property
    def command_type(self) -> str:
        return "GetProduct"

    def handle(self, command: Command) -> CommandResult:
        """Handle get product command."""
        if not isinstance(command, GetProductCommand):
            return CommandResult.error(f"Invalid command type: {type(command)}")

        if not command.entity_id:
            return CommandResult.error("Product ID is required")

        result = self.repository.find_by_id(command.entity_id, command.tenant_id)
        if not result:
            return CommandResult.error(f"Product not found: {command.entity_id}")

        return CommandResult.ok(result)


class ListProductsHandler(QueryHandler):
    """Handler for listing products."""

    def __init__(self, repository: ProductRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus

    @property
    def command_type(self) -> str:
        return "ListProducts"

    def handle(self, command: Command) -> CommandResult:
        """Handle list products command."""
        if not isinstance(command, ListProductsCommand):
            return CommandResult.error(f"Invalid command type: {type(command)}")

        try:
            filters = command.filters or {}
            pagination = command.pagination or {}

            result = self.repository.find_all(
                tenant_id=command.tenant_id,
                search=filters.get("search", command.search),
                category=filters.get("category", command.category),
                is_active=filters.get("is_active", command.is_active),
                min_price=filters.get("min_price", command.min_price),
                max_price=filters.get("max_price", command.max_price),
                page=pagination.get("page", 1),
                per_page=pagination.get("per_page", 20),
                sort_by=pagination.get("sort_by", "name"),
                sort_order=pagination.get("sort_order", "asc"),
            )

            return CommandResult.ok(result)
        except Exception as e:
            logger.error(f"Error listing products: {e}")
            return CommandResult.error(f"Failed to list products: {str(e)}")


class UpdateStockHandler(CommandHandler):
    """Handler for updating product stock."""

    def __init__(self, repository: ProductRepository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus
        self.outbox = outbox or get_outbox_service()

    @property
    def command_type(self) -> str:
        return "UpdateStock"

    def handle(self, command: Command) -> CommandResult:
        """Handle update stock command."""
        if not isinstance(command, UpdateStockCommand):
            return CommandResult.error(f"Invalid command type: {type(command)}")

        if not command.product_id:
            return CommandResult.error("Product ID is required")

        existing = self.repository.find_by_id(command.product_id, command.tenant_id)
        if not existing:
            return CommandResult.error(f"Product not found: {command.product_id}")

        if not existing.get("track_inventory"):
            return CommandResult.error("Product does not track inventory")

        try:
            old_stock = existing["current_stock"]
            result = self.repository.update(
                command.product_id,
                command.tenant_id,
                {"current_stock": command.new_stock},
                commit=False,
            )

            new_stock = result["new"]["current_stock"]

            event = ProductStockChangedEvent(
                product_id=command.product_id,
                old_stock=old_stock,
                new_stock=new_stock,
                reason=command.reason,
                tenant_id=command.tenant_id
            )
            events = [(event, "product")]

            if new_stock <= existing.get("reorder_level", 0):
                low_stock_event = ProductLowStockEvent(
                    product_id=command.product_id,
                    current_stock=new_stock,
                    reorder_level=existing.get("reorder_level", 0),
                    tenant_id=command.tenant_id
                )
                events.append((low_stock_event, "product"))

            _commit_with_events(self, *events)

            return CommandResult.ok(result["new"])
        except Exception as e:
            self.repository.db.session.rollback()
            logger.error(f"Error updating stock: {e}")
            return CommandResult.error(f"Failed to update stock: {str(e)}")
