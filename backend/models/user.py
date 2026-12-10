"""Compatibility exports for user models during the module migration."""

from backend.modules.users.infrastructure.models import (
    User,
)

__all__ = [
    "User",
]
