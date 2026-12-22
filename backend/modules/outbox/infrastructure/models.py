# mypy: disable-error-code="name-defined"
"""Transactional outbox persistence model (SPEC-05).

An event row is written in the same transaction as the state change that
produced it. A relay later publishes unpublished rows on the domain event bus
and marks them as published, giving at-least-once delivery.
"""

from datetime import UTC, datetime

from backend.extensions import db
from backend.kernel.event_bus import DomainEvent


class ProcessedEvent(db.Model):
    """Marks an event as consumed by a named consumer (idempotency)."""

    __tablename__ = "processed_event"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    event_id = db.Column(db.String(36), nullable=False, index=True)
    consumer = db.Column(db.String(150), nullable=False, index=True)
    processed_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )
    event_type = db.Column(db.String(150), nullable=True)
    tenant_id = db.Column(db.Integer, nullable=True, index=True)

    __table_args__ = (
        db.UniqueConstraint(
            "event_id", "consumer", name="uq_processed_event_event_id_consumer"
        ),
    )

    def __repr__(self) -> str:
        return f"<ProcessedEvent {self.consumer} {self.event_id}>"


class OutboxEvent(db.Model):
    __tablename__ = "outbox_event"

    id = db.Column(db.String(36), primary_key=True)
    tenant_id = db.Column(db.Integer, nullable=True, index=True)
    aggregate = db.Column(db.String(100), nullable=False, index=True)
    event_type = db.Column(db.String(150), nullable=False, index=True)
    event_version = db.Column(db.Integer, nullable=False, default=1)
    payload = db.Column(db.JSON, nullable=False)
    occurred_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )
    published_at = db.Column(db.DateTime(timezone=True), nullable=True, index=True)
    correlation_id = db.Column(db.String(36), nullable=True)
    causation_id = db.Column(db.String(36), nullable=True)
    actor = db.Column(db.JSON, nullable=True)

    def to_domain_event(self) -> DomainEvent:
        occurred_at = self.occurred_at
        if occurred_at is not None and occurred_at.tzinfo is None:
            occurred_at = occurred_at.replace(tzinfo=UTC)
        return DomainEvent(
            event_type=self.event_type,
            payload=self.payload,
            event_id=self.id,
            version=self.event_version,
            tenant_id=self.tenant_id,
            occurred_at=occurred_at or datetime.now(UTC),
            correlation_id=self.correlation_id,
            causation_id=self.causation_id,
            actor=self.actor,
        )

    def __repr__(self) -> str:
        return f"<OutboxEvent {self.event_type} ({self.id})>"
