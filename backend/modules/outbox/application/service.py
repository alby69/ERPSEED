"""Transactional outbox service and relay (SPEC-05)."""

import logging
from datetime import datetime, timezone
from typing import Optional

from backend.extensions import db
from backend.kernel.event_bus import DomainEvent, EventBus
from backend.modules.outbox.infrastructure.models import OutboxEvent
from backend.shared.events.event_bus import get_event_bus

logger = logging.getLogger(__name__)


def _payload_tenant(event: DomainEvent):
    """Fall back to the tenant carried in the payload (legacy event classes)."""
    payload = getattr(event, "payload", None)
    if isinstance(payload, dict):
        return payload.get("tenant_id")
    return None


class OutboxService:
    """Stages domain events in the current session and relays them later.

    ``record`` only adds the row: the caller keeps control of the transaction,
    so the event is committed together with the state change. ``publish_pending``
    is the relay: it publishes unpublished rows on the bus and marks them.
    """

    def __init__(self, session=None, event_bus: Optional[EventBus] = None):
        self._session = session
        self._event_bus = event_bus

    @property
    def session(self):
        return self._session or db.session

    @property
    def event_bus(self) -> EventBus:
        return self._event_bus or get_event_bus()

    def record(self, event: DomainEvent, aggregate: str) -> OutboxEvent:
        """Stage ``event`` in the current transaction (no commit)."""
        if not aggregate:
            raise ValueError("aggregate is required to record an outbox event")

        row = OutboxEvent(
            id=event.event_id,
            tenant_id=getattr(event, "tenant_id", None) or _payload_tenant(event),
            aggregate=aggregate,
            event_type=event.event_type,
            event_version=getattr(event, "version", 1),
            payload=event.payload,
            occurred_at=getattr(event, "occurred_at", None)
            or datetime.now(timezone.utc),
            correlation_id=getattr(event, "correlation_id", None),
            causation_id=getattr(event, "causation_id", None),
            actor=getattr(event, "actor", None),
        )
        self.session.add(row)
        return row

    def publish_pending(self, limit: int = 100) -> int:
        """Relay up to ``limit`` unpublished events, returning how many were sent."""
        session = self.session
        rows = (
            session.query(OutboxEvent)
            .filter(OutboxEvent.published_at.is_(None))
            .order_by(OutboxEvent.occurred_at)
            .limit(limit)
            .all()
        )
        if not rows:
            return 0

        event_ids = [row.id for row in rows]
        for row in rows:
            self.event_bus.publish(row.to_domain_event())

        published_at = datetime.now(timezone.utc)
        session.query(OutboxEvent).filter(OutboxEvent.id.in_(event_ids)).update(
            {OutboxEvent.published_at: published_at},
            synchronize_session=False,
        )
        session.commit()
        logger.info("Relayed %s outbox event(s)", len(event_ids))
        return len(event_ids)

    def pending_count(self) -> int:
        return (
            self.session.query(OutboxEvent)
            .filter(OutboxEvent.published_at.is_(None))
            .count()
        )


_outbox_service: Optional[OutboxService] = None


def get_outbox_service() -> OutboxService:
    global _outbox_service
    if _outbox_service is None:
        _outbox_service = OutboxService()
    return _outbox_service


def reset_outbox_service() -> OutboxService:
    global _outbox_service
    _outbox_service = OutboxService()
    return _outbox_service
