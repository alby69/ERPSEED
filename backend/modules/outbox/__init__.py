"""Outbox module — transactional, at-least-once delivery of domain events."""

from .application.service import (
    OutboxService,
    get_outbox_service,
    reset_outbox_service,
)

__all__ = ["OutboxService", "get_outbox_service", "reset_outbox_service"]
