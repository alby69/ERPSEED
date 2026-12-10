"""Compatibility shim for the former core event bus.

Historically this module hosted a second ``EventBus`` implementation with an
optional Redis publisher. Events are now dispatched through the single bus in
:mod:`backend.shared.events.event_bus`; Redis fan-out, if needed again, becomes
a consumer of that bus rather than a parallel dispatcher.
"""

from backend.shared.events.event_bus import (
    DomainEvent,
    EventBus,
    get_event_bus,
    reset_event_bus,
)

__all__ = ["DomainEvent", "EventBus", "get_event_bus", "reset_event_bus"]
