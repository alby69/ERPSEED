"""Compatibility re-export; canonical schemas live in ``backend.core.schemas``."""

from backend.core.schemas.schemas import *  # noqa: F403

__all__ = [name for name in globals() if not name.startswith("_")]
