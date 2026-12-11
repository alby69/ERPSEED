"""Compatibility re-export; canonical service lives in ``projects``."""

from backend.modules.projects.service import ProjectService

__all__ = ["ProjectService"]
