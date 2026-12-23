"""
Service Container Module - Unified Wiring

Implements a unified Dependency Injection container for the ERPSeed platform.
Replaces the dual registries (app.container + get_container()) with explicit
constructors composed in app/. Each module exposes at most one register(context).

Supported patterns:
- register(context): registers services into the given context
- Module-level functions for getting registered services
"""
from collections.abc import Callable
from typing import Any


class ServiceContainer:
    """
    DI Container for managing service instances.
    """

    def __init__(self):
        self._providers: dict[str, Callable] = {}
        self._singletons: dict[str, bool] = {}
        self._instances: dict[str, Any] = {}

    def register(self, name: str, provider: Callable, singleton: bool = False):
        """
        Registra un provider di servizi.

        Args:
            name (str): Il nome del servizio.
            provider (Callable): Una funzione che crea un'istanza del servizio.
            singleton (bool): Se True, il servizio sarà un singleton (creato una sola volta).
        """
        self._providers[name] = provider
        if singleton:
            self._singletons[name] = True

    def get(self, name: str) -> Any:
        """
        Risolve e restituisce un'istanza di un servizio.

        Args:
            name (str): Il nome del servizio da risolvere.

        Returns:
            Any: Un'istanza del servizio.

        Raises:
            KeyError: Se il servizio non è registrato.
        """
        if name not in self._providers:
            raise KeyError(f"Service '{name}' not found in container.")

        if name in self._instances:
            return self._instances[name]

        instance = self._providers[name]()

        if name in self._singletons:
            self._instances[name] = instance

        return instance


# Module-level container - replaced by app-level composition
# Modules should use their own local register() instead of get_global_container()
_module_container = ServiceContainer()

def get_module_container() -> ServiceContainer:
    """Return the module-level container (for backward compatibility)."""
    return _module_container


def get_container() -> ServiceContainer:
    """Restituisce l'istanza del service container (per compatibilità).
    I moduli dovrebbero usare register(container) invece di get_container().
    """
    return _module_container