"""
Tenant Middleware
-----------------
Resolves the active tenant for each request.

The signed JWT claim is authoritative (SPEC-08 / F-04): when a valid token
carries ``tenant_id``, an explicit header or subdomain is accepted only when it
is coherent with the claim, otherwise the request is rejected with 403.

For unauthenticated endpoints the tenant may still be selected through the
``X-Tenant-ID`` header or a subdomain, preserving the public API behaviour.
"""
import logging

from flask import abort, g, request
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request

from backend.core.models import Tenant
from backend.core.services.tenant import TenantContext

logger = logging.getLogger(__name__)


class TenantMiddleware:
    """Resolve and validate the tenant context of the current request."""

    @staticmethod
    def init_app(app):
        """Register middleware with Flask app."""
        app.before_request(TenantMiddleware._before_request)
        app.after_request(TenantMiddleware._after_request)

    @staticmethod
    def _before_request():
        """Resolve the tenant and enforce JWT claim coherence."""
        TenantContext.clear()

        claims = TenantMiddleware._jwt_claims()
        jwt_tenant_id = TenantMiddleware._as_int(claims.get("tenant_id"))
        jwt_tenant_slug = claims.get("tenant_slug")

        header_tenant_id = request.headers.get("X-Tenant-ID", type=int)
        subdomain = TenantMiddleware._subdomain()

        if jwt_tenant_id is not None:
            if header_tenant_id is not None and header_tenant_id != jwt_tenant_id:
                abort(403, description="Tenant header is not coherent with token claims")
            if subdomain:
                subdomain_tenant = Tenant.query.filter_by(slug=subdomain).first()
                if subdomain_tenant and subdomain_tenant.id != jwt_tenant_id:
                    abort(403, description="Tenant subdomain is not coherent with token claims")
                if jwt_tenant_slug and subdomain != jwt_tenant_slug:
                    abort(403, description="Tenant subdomain is not coherent with token claims")
            tenant = Tenant.query.filter_by(id=jwt_tenant_id, is_active=True).first()
        elif header_tenant_id is not None:
            tenant = Tenant.query.filter_by(id=header_tenant_id, is_active=True).first()
        elif subdomain:
            tenant = Tenant.query.filter_by(slug=subdomain, is_active=True).first()
        else:
            tenant = None

        g._jwt_tenant_id = jwt_tenant_id
        if tenant is not None:
            TenantContext.set_tenant(tenant)
            g._tenant_id = tenant.id
            g._tenant_slug = tenant.slug

            user_id = TenantMiddleware._as_int(get_jwt_identity()) if claims else None
            if user_id is not None:
                from backend.extensions import db
                from backend.modules.users.infrastructure.models import User

                user = db.session.get(User, user_id)
                if user is not None:
                    TenantContext.set_user(user)

    @staticmethod
    def _jwt_claims() -> dict:
        """Return verified JWT claims, or an empty dict when unauthenticated."""
        try:
            verify_jwt_in_request(optional=True)
            return dict(get_jwt())
        except Exception as exc:  # no token, expired or invalid token
            logger.debug("JWT claims unavailable: %s", exc)
            return {}

    @staticmethod
    def _as_int(value):
        try:
            return int(value) if value is not None else None
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _subdomain():
        """Return the tenant subdomain when the host is not local."""
        host = request.host
        if not host or "." not in host or host.startswith("localhost"):
            return None
        subdomain = host.split(".", 1)[0]
        return None if subdomain in ("www", "api", "admin", "app") else subdomain

    @staticmethod
    def _after_request(response):
        """Echo the resolved tenant to the frontend."""
        tenant_id = getattr(g, "_tenant_id", None)
        tenant_slug = getattr(g, "_tenant_slug", None)
        if tenant_id:
            response.headers["X-Tenant-ID"] = str(tenant_id)
        if tenant_slug:
            response.headers["X-Tenant-Slug"] = tenant_slug
        return response


def setup_tenant_middleware(app):
    """Setup function for tenant middleware."""
    TenantMiddleware.init_app(app)
