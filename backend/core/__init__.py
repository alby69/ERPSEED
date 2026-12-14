"""
ERPSeed Core Module.

Provides:
- Multi-tenant support
- Authentication & Authorization
- User management
- Audit logging
"""
from backend.core.api import auth_bp, tenant_bp
from backend.core.events.capabilities import capability, capability_registry
from backend.core.middleware import TenantMiddleware, setup_tenant_middleware
from backend.core.models import AuditLog, BaseModel, Tenant, TimestampMixin
from backend.core.services import (
    AuthService,
    Permission,
    PermissionService,
    TenantContext,
    get_current_tenant,
    get_current_tenant_id,
    get_current_user,
    get_current_userId,
    tenant_required,
)
from backend.modules.users.infrastructure.models import User

__version__ = '1.0.0'

__all__ = [
    # Models
    'BaseModel',
    'TimestampMixin',
    'Tenant',
    'User',
    'AuditLog',
    # Services
    'TenantContext',
    'AuthService',
    'Permission',
    'PermissionService',
    # Helpers
    'tenant_required',
    'get_current_tenant',
    'get_current_user',
    'get_current_tenant_id',
    'get_current_userId',
    # Middleware
    'TenantMiddleware',
    'setup_tenant_middleware',
    # API
    'auth_bp',
    'tenant_bp',
    # Capabilities
    'capability_registry',
    'capability',
]
