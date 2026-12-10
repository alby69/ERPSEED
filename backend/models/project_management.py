"""Compatibility exports for project_management models during the module migration."""

from backend.modules.project_management.infrastructure.models import (
    BusinessProject,
    Timesheet,
    TimesheetLine,
)

__all__ = [
    "BusinessProject",
    "Timesheet",
    "TimesheetLine",
]
