from pathlib import Path
from typing import Any

from backend.kernel import CommandBus, EventBus, SystemClock
from .module_registry import ModuleRegistry


class CompositionRoot:
    def __init__(
        self,
        modules_dir: Path,
        state_path: Path | None = None,
        event_bus: Any | None = None,
    ):
        self.event_bus = event_bus if event_bus is not None else EventBus()
        self.command_bus = CommandBus()
        self.clock = SystemClock()
        self.module_registry = ModuleRegistry.scan(modules_dir, state_path)
