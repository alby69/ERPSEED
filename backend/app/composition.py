from pathlib import Path
from typing import Any

from backend.kernel import CommandBus, SystemClock
from backend.shared.events.event_bus import get_event_bus
from .module_registry import ModuleRegistry


class CompositionRoot:
    def __init__(
        self,
        modules_dir: Path,
        state_path: Path | None = None,
        event_bus: Any | None = None,
    ):
        self.event_bus = event_bus if event_bus is not None else get_event_bus()
        self.command_bus = CommandBus()
        self.clock = SystemClock()
        self.module_registry = ModuleRegistry.scan(modules_dir, state_path)
