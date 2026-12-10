"""Compatibility exports for user_role models during the module migration."""

from backend.modules.users.infrastructure.models import (
    UserRole,
)

__all__ = [
    "UserRole",
]
