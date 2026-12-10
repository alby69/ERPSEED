"""Service adapters owned by the outbox module."""

from .service import OutboxService, get_outbox_service, reset_outbox_service

__all__ = ["OutboxService", "get_outbox_service", "reset_outbox_service"]
