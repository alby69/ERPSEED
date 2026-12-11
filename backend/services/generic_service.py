"""Compatibility re-export; canonical implementation lives in ``backend.core``."""

from backend.core.services.generic_service import *  # noqa: F403

__all__ = [name for name in globals() if not name.startswith("_")]
