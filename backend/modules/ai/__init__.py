"""
AI Assistant module for FlaskERP.

The service is imported lazily so that persistence models owned by this module
can be imported without pulling in the service layer (which itself imports
``backend.models``).
"""
import importlib

_LAZY_EXPORTS = {
    "AIService": "service",
    "get_ai_service": "service",
    "ai_service": "service",
}

__all__ = ["AIService", "get_ai_service", "ai_service"]


def __getattr__(name):
    target = _LAZY_EXPORTS.get(name)
    if target is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module = importlib.import_module(f"{__name__}.{target}")
    return getattr(module, name)


def __dir__():
    return sorted(__all__)
