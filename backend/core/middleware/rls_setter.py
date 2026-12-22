"""
Row-Level Security tenant context.

Bind the request tenant to the PostgreSQL transaction using
``set_config('app.tenant_id', ...)`` so that RLS policies
effective on ``app.tenant_id`` filter rows automatically.

Policies are installed by ``backend/migrations/001_rls_tenant_isolation.sql``.
Without a resolved tenant the sentinel ``-1`` is used so RLS fails closed.

This works alongside the ``do_orm_execute`` query scoping hook
in ``backend/core/services/tenant/tenant_filter.py``.
"""
import logging

from flask import g, has_request_context
from sqlalchemy import text

from backend.extensions import db

logger = logging.getLogger(__name__)

NO_TENANT = "-1"


def set_rls_tenant_context():
    """Bind the request tenant to the current database transaction.

    Called via Flask ``before_request``.  Uses the tenant that
    ``TenantMiddleware`` has already resolved from the JWT claims
    (or ``X-Tenant-ID`` header) and stored in ``g._tenant_id``.
    """
    if db.engine.dialect.name != "postgresql":
        return

    if not has_request_context():
        return

    tenant_id = getattr(g, "_tenant_id", None)
    value = str(tenant_id) if tenant_id is not None else NO_TENANT
    try:
        db.session.connection().execute(
            text("SELECT set_config('app.tenant_id', :tenant_id, true)"),
            {"tenant_id": value},
        )
    except Exception:
        logger.exception("Unable to set RLS tenant context (tenant=%s)", value)
        raise


def init_rls_for_app(app):
    """Enable transaction-scoped RLS context for every request."""
    app.before_request(set_rls_tenant_context)
    logger.info("RLS tenant context registered")