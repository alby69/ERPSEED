"""Compatibility exports for project models during the module migration."""

from backend.modules.projects.infrastructure.models import (
    Project,
    project_members,
)

__all__ = [
    "Project",
    "project_members",
]
