import importlib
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

    def register_blueprints(self, api: Any) -> None:
        """Register API blueprints declared by enabled manifests, in dependency order."""
        for blueprint_spec in self.module_registry.blueprints():
            module = importlib.import_module(blueprint_spec.module)
            blueprint = getattr(module, blueprint_spec.attribute)
            options: dict[str, str] = {}
            if blueprint_spec.name is not None:
                options["name"] = blueprint_spec.name
            if blueprint_spec.url_prefix is not None:
                options["url_prefix"] = blueprint_spec.url_prefix
            api.register_blueprint(blueprint, **options)
