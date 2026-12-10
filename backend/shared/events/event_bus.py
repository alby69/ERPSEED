"""Global accessor for the single application event bus.

The bus implementation lives in :mod:`backend.kernel.event_bus`. This module
only owns the process-wide instance and its lifecycle helpers, so application
code (and the DI container) always shares one bus.
"""

import logging

from backend.kernel.event_bus import DomainEvent, EventBus

logger = logging.getLogger(__name__)

_event_bus = EventBus()


def get_event_bus() -> EventBus:
    """Return the process-wide event bus instance."""
    return _event_bus


def reset_event_bus() -> EventBus:
    """Replace the global bus with a fresh one (tests and bootstrap only)."""
    global _event_bus
    _event_bus = EventBus()
    logger.debug("EventBus reset.")
    return _event_bus


__all__ = ["DomainEvent", "EventBus", "get_event_bus", "reset_event_bus"]
