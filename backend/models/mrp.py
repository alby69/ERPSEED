"""Compatibility exports for MRP models during the module migration."""

from backend.modules.mrp.infrastructure.models import MRPRun, MRPSuggestion

__all__ = ["MRPRun", "MRPSuggestion"]
