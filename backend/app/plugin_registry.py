"""Plugin/module lifecycle registry (formerly ``backend.plugins``).

This module keeps the small amount of lifecycle machinery that is still needed
for module menu/widget contributions and tenant enable/disable hooks. The
concrete modules live under ``backend/modules/<name>/`` and may expose an
optional ``plugin.py``.

The manifest-based kernel registry lives in :mod:`backend.app.module_registry`;
this registry is only about optional module plugin hooks.
"""

from abc import ABC, abstractmethod
import importlib
import os
from pathlib import Path
from typing import Dict, List, Optional, Type


MODULES_DIR = Path(__file__).resolve().parents[1] / "modules"


class BasePlugin(ABC):
    """Base class for optional module plugin hooks."""

    # Metadata
    name: str = "base_plugin"
    version: str = "1.0.0"
    description: str = "Base plugin"
    icon: str = "box"

    # Licensing
    is_free: bool = True
    price: Optional[float] = None
    plan_required: str = "starter"

    # Dependencies
    dependencies: List[str] = []
    core_version_min: str = "1.0.0"

    def __init__(self, app=None, db=None, api=None):
        self.app = app
        self.db = db
        self.api = api
        self._enabled = False

    @property
    def enabled(self) -> bool:
        return self._enabled

    @abstractmethod
    def register(self):
        """Register the plugin's resources (blueprints, routes, etc.)."""

    @abstractmethod
    def init_db(self):
        """Initialize plugin-specific database models."""

    def install(self):
        self._enabled = True
        self.register()
        self.init_db()

    def uninstall(self):
        self._enabled = False

    def before_request(self, tenant_id: int):
        pass

    def after_request(self, response, tenant_id: int):
        return response

    def on_enable(self, tenant_id: int, config: dict):
        pass

    def on_disable(self, tenant_id: int):
        pass

    def on_event(self, event_type: str, event_data: dict):
        pass

    def subscribe_to_events(self, event_bus) -> list:
        return []

    def get_menu_items(self, tenant_id: int) -> List[dict]:
        return []

    def get_widgets(self, tenant_id: int) -> List[dict]:
        return []

    def get_api_routes(self) -> List[str]:
        return []

    def validate_license(self, license_key: str, tenant_id: int) -> bool:
        return True

    def get_info(self) -> Dict:
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "icon": self.icon,
            "dependencies": self.dependencies,
            "is_free": self.is_free,
            "price": self.price,
            "plan_required": self.plan_required,
            "enabled": self.enabled,
        }


class PluginMixin:
    """Mixin that adds plugin support to a Flask app."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._plugin_registry = {}

    @property
    def plugins(self):
        return self._plugin_registry

    def register_plugin(self, plugin: BasePlugin):
        self._plugin_registry[plugin.name] = plugin

    def get_plugin(self, name: str) -> Optional[BasePlugin]:
        return self._plugin_registry.get(name)

    def enable_plugin(self, name: str) -> bool:
        plugin = self.get_plugin(name)
        if plugin and not plugin.enabled:
            plugin.install()
            return True
        return False

    def disable_plugin(self, name: str) -> bool:
        plugin = self.get_plugin(name)
        if plugin and plugin.enabled:
            plugin.uninstall()
            return True
        return False


class PluginRegistry:
    """Registry for optional module plugin hooks."""

    _plugins: Dict[str, BasePlugin] = {}
    _plugin_classes: Dict[str, Type[BasePlugin]] = {}
    _enabled_plugins: List[str] = []

    @classmethod
    def register(cls, plugin_class: Type[BasePlugin], name: str = None):
        plugin_name = name or plugin_class.name
        cls._plugin_classes[plugin_name] = plugin_class

    @classmethod
    def get(cls, name: str) -> Optional[BasePlugin]:
        return cls._plugins.get(name)

    @classmethod
    def get_all(cls) -> Dict[str, BasePlugin]:
        return cls._plugins.copy()

    @classmethod
    def get_enabled(cls) -> List[BasePlugin]:
        return [p for p in cls._plugins.values() if p.enabled]

    @classmethod
    def enable(cls, name: str, app=None, db=None, api=None) -> bool:
        if name in cls._plugins and cls._plugins[name].enabled:
            return True
        if name not in cls._plugin_classes:
            raise ValueError(f"Plugin '{name}' not registered")

        plugin_class = cls._plugin_classes[name]
        plugin = plugin_class(app=app, db=db, api=api)
        cls._plugins[name] = plugin
        cls._enabled_plugins.append(name)
        plugin.install()
        return True

    @classmethod
    def disable(cls, name: str) -> bool:
        if name not in cls._plugins:
            return False
        cls._plugins[name].uninstall()
        del cls._plugins[name]
        if name in cls._enabled_plugins:
            cls._enabled_plugins.remove(name)
        return True

    @classmethod
    def init_app(cls, app, api, db):
        for name in cls._enabled_plugins:
            plugin = cls._plugins.get(name)
            if plugin is not None:
                plugin.app = app
                plugin.db = db
                plugin.api = api

    @classmethod
    def discover_plugins(cls, modules_dir=None, enabled=None):
        modules_dir = Path(modules_dir or MODULES_DIR)
        if not modules_dir.exists():
            return
        for item in sorted(os.listdir(modules_dir)):
            item_path = modules_dir / item
            if enabled is not None and item not in enabled:
                continue
            if item_path.is_dir() and not item.startswith("_"):
                if (item_path / "plugin.py").exists():
                    cls._discover_plugin(item)

    @classmethod
    def _discover_plugin(cls, name: str):
        module_name = f"backend.modules.{name}.plugin"
        try:
            module = importlib.import_module(module_name)
        except ImportError as exc:
            print(f"Failed to import plugin {name}: {exc}")
            return
        if hasattr(module, "get_plugin"):
            plugin_class = module.get_plugin()
            if plugin_class:
                cls.register(plugin_class)

    @classmethod
    def list_plugins(cls) -> List[Dict]:
        return [
            {
                "name": name,
                "class": plugin_class.__name__,
                "enabled": name in cls._enabled_plugins,
            }
            for name, plugin_class in cls._plugin_classes.items()
        ]


def register_plugin(plugin_class: Type[BasePlugin]):
    """Decorator that registers a plugin class on the module registry."""
    PluginRegistry.register(plugin_class)
    return plugin_class


def create_plugin_manager(app=None, api=None, container=None, enabled_modules=None):
    """Create a plugin manager and enable discovered plugins of enabled modules."""
    manager = PluginRegistry()
    if app:
        manager.discover_plugins(enabled=enabled_modules)
        for name in list(manager._plugin_classes):
            if enabled_modules is not None and name not in enabled_modules:
                continue
            try:
                manager.enable(name, app=app, db=None, api=api)
            except Exception as exc:  # pragma: no cover - defensive startup log
                print(f"Failed to enable plugin {name}: {exc}")
    return manager


__all__ = [
    "BasePlugin",
    "PluginMixin",
    "PluginRegistry",
    "create_plugin_manager",
    "register_plugin",
]
