from collections import defaultdict
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class DomainEvent:
    event_type: str
    payload: dict


class EventBus:
    def __init__(self):
        self._handlers = defaultdict(list)

    def subscribe(self, event_type: str, handler: Callable):
        self._handlers[event_type].append(handler)

    def publish(self, event: DomainEvent):
        for handler in tuple(self._handlers[event.event_type]):
            handler(event)
