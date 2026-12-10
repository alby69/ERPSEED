"""Compatibility exports for crm models during the module migration."""

from backend.modules.crm.infrastructure.models import (
    Lead,
    Opportunity,
)

__all__ = [
    "Lead",
    "Opportunity",
]
