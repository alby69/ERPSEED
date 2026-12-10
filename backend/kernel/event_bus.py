"""Domain events and the single in-process event bus.

This is the canonical eventing primitive for the whole application. Every
module publishes and subscribes through this event type and bus; the
``backend.shared.events`` and ``backend.core.event_bus`` modules are thin
compatibility shims over this implementation.

Event envelope
--------------
Events carry the metadata required by the enterprise specification
(SPEC-05): ``event_id``, ``version``, ``tenant_id``, ``occurred_at``,
``correlation_id``, ``causation_id`` and ``actor``. The fields have defaults
so existing domain event subclasses that only provide ``event_type`` and
``payload`` keep working unchanged.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
import logging
from typing import Any, Callable, Dict, List, Optional

from .ids import new_id

logger = logging.getLogger(__name__)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class DomainEvent:
    """A domain event with a versioned, self-describing envelope."""

    event_type: str
    payload: Any
    event_id: str = field(default_factory=new_id)
    version: int = 1
    tenant_id: Optional[Any] = None
    occurred_at: datetime = field(default_factory=_utcnow)
    correlation_id: Optional[str] = None
    causation_id: Optional[str] = None
    actor: Optional[Dict[str, Any]] = None

    def as_dict(self) -> Dict[str, Any]:
        """Return the serializable envelope (used by webhooks and the outbox)."""
        return {
            "id": self.event_id,
            "type": self.event_type,
            "version": self.version,
            "tenant_id": self.tenant_id,
            "occurred_at": self.occurred_at.isoformat(),
            "correlation_id": self.correlation_id,
            "causation_id": self.causation_id,
            "actor": self.actor,
            "payload": self.payload,
        }


class EventBus:
    """Synchronous in-process event bus.

    Handlers are isolated: one failing handler is logged and does not prevent
    the remaining handlers from running. Delivery guarantees, persistence and
    idempotency belong to the transactional outbox (a later Phase 7.3 block);
    this bus is the in-process dispatcher that the outbox relay feeds.
    """

    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = defaultdict(list)

    def subscribe(self, event_type: str, handler: Callable) -> None:
        self._handlers[event_type].append(handler)
        handler_name = getattr(handler, "__name__", handler.__class__.__name__)
        logger.debug("Handler %s subscribed to event '%s'", handler_name, event_type)

    def unsubscribe(self, event_type: str, handler: Callable) -> None:
        if handler in self._handlers.get(event_type, ()):
            self._handlers[event_type].remove(handler)
            handler_name = getattr(handler, "__name__", handler.__class__.__name__)
            logger.debug(
                "Handler %s unsubscribed from event '%s'", handler_name, event_type
            )

    def publish(self, event: DomainEvent) -> None:
        event_type = event.event_type
        logger.debug(
            "Publishing event '%s' (%s) with payload: %s",
            event_type,
            getattr(event, "event_id", "?"),
            event.payload,
        )
        # Snapshot handlers for this type plus any wildcard ("*") handlers.
        called = tuple(self._handlers.get(event_type, ()))
        wildcard = tuple(self._handlers.get("*", ())) if event_type != "*" else ()
        handlers = called + tuple(h for h in wildcard if h not in called)
        for handler in handlers:
            handler_name = getattr(handler, "__name__", handler.__class__.__name__)
            try:
                handler(event)
                logger.debug(
                    "Handler %s executed for event '%s'", handler_name, event_type
                )
            except Exception:  # noqa: BLE001 - handlers must not break the publisher
                logger.exception(
                    "Error executing handler %s for event '%s'",
                    handler_name,
                    event_type,
                )

    def clear(self) -> None:
        """Drop every subscription (test/bootstrap helper)."""
        self._handlers.clear()
