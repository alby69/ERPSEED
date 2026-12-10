"""Compatibility exports for chart models during the module migration."""

from backend.modules.analytics.infrastructure.models import (
    ChartLibraryConfig,
)

__all__ = [
    "ChartLibraryConfig",
]
