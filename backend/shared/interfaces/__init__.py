"""
Interfaces Package - Service interfaces for dependency injection.
"""

from .i_crud_service import IAuthService, ICrudService, ITenantService

__all__ = [
    "ICrudService",
    "IAuthService",
    "ITenantService",
]
