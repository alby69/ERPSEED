"""
Core services package.

Struttura:
- auth/: Servizi di autenticazione
  - auth_service.py: Servizio principale login/register
  - jwt_service.py: Gestione token JWT (nuovo)
  - permission_service.py: Gestione permessi
- tenant/: Servizi tenant
  - tenant_service.py: Gestione CRUD tenant
  - tenant_context.py: Contesto richiesta (re-export)
  - tenant/tenant_filter.py: Filtri automatici
"""
from backend.core.services.auth.jwt_service import JWTService
from backend.core.services.auth_service import AuthService
from backend.core.services.permission_service import (
    Permission,
    PermissionService,
)
from backend.core.services.tenant_context import (
    TenantContext,
    get_current_tenant,
    get_current_tenant_id,
    get_current_user,
    get_current_userId,
    tenant_required,
)

__all__ = [
    'TenantContext',
    'tenant_required',
    'get_current_tenant',
    'get_current_user',
    'get_current_tenant_id',
    'get_current_userId',
    'AuthService',
    'JWTService',
    'Permission',
    'PermissionService',
]
