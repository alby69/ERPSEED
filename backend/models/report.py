"""Compatibility exports for report models during the module migration."""

from backend.modules.report_designer.infrastructure.models import (
    Report,
    ReportExecution,
)

__all__ = [
    "Report",
    "ReportExecution",
]
