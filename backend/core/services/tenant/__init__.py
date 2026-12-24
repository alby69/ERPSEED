"""
Tenant services package.
Contiene i servizi per la gestione dei tenant.

Struttura:
- tenant_service.py: Servizio principale per la gestione dei tenant
- tenant_filter.py: Contesto tenant in contextvars, scoping ORM e system_context

Esportazioni:
- TenantContext: Contesto unificato per tenant/user
- TenantContextError: Errore fail-closed su accesso tenant-scoped senza contesto
- system_context / get_system_context_reason: Bypass esplicito e tracciato
- scoping_criteria: Criteri with_loader_criteria per l'hook do_orm_execute
- tenant_required: Decorator per richiedere tenant
"""
from backend.core.services.tenant.tenant_filter import (
    TenantContext,
    TenantContextError,
    get_current_tenant,
    get_current_tenant_id,
    get_current_user,
    get_current_userId,
    get_system_context_reason,
    scoping_criteria,
    system_context,
    tenant_required,
)

__all__ = [
    'TenantContext',
    'TenantContextError',
    'system_context',
    'get_system_context_reason',
    'scoping_criteria',
    'tenant_required',
    'get_current_tenant',
    'get_current_user',
    'get_current_tenant_id',
    'get_current_userId',
]
