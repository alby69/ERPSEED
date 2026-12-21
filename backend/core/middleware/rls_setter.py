"""
Row-Level Security tenant context.

The tenant selected by :class:`TenantMiddleware` is published to PostgreSQL as
``app.tenant_id`` on the *same connection and transaction* used by the request.
``set_config(..., true)`` is the parameterised equivalent of ``SET LOCAL``:
it lasts for the current transaction and cannot be used for SQL injection.

Policies are installed by ``backend/migrations/001_rls_tenant_isolation.sql``.
Without a resolved tenant the sentinel ``-1`` is used so RLS fails closed.
"""
import logging

from flask import g
from sqlalchemy import text

from backend.extensions import db

logger = logging.getLogger(__name__)

NO_TENANT = "-1"


def set_rls_tenant_context():
    """Bind the request tenant to the current database transaction."""
    if db.engine.dialect.name != "postgresql":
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
