from collections.abc import Callable
from typing import Any


class CommandBus:
    def __init__(self) -> None:
        self._handlers: dict[type, Callable[[Any], Any]] = {}

    def register(self, command_type: type, handler: Callable[[Any], Any]) -> None:
        self._handlers[command_type] = handler

    def execute(self, command: object) -> Any:
        handler = self._handlers.get(type(command))
        if handler is None:
            raise KeyError(f"No handler registered for {type(command).__name__}")
        return handler(command)
