"""
Tenant Middleware
-----------------
This module handles multi-tenancy logic at the request level.

Responsibilities:
- Identifying the tenant from 'X-Tenant-ID' header, subdomain, JWT claims, or OIDC claims
- Setting the global TenantContext for the duration of the request
- Providing headers in the response for frontend identification
"""
from flask import g, request, current_app
import logging

from backend.core.models import Tenant
from backend.core.services.tenant import TenantContext

logger = logging.getLogger(__name__)


class TenantMiddleware:
    """
    Handles multi-tenancy logic at the request level.

    Responsibilities:
    - Identifying the tenant from 'X-Tenant-ID' header, subdomain, JWT claims, or OIDC claims
    - Setting the global TenantContext for the duration of the request
    - Providing headers in the response for frontend identification
    """

    @staticmethod
    def init_app(app):
        """Register middleware with Flask app."""
        app.before_request(TenantMiddleware._before_request)
        app.after_request(TenantMiddleware._after_request)

    @staticmethod
    def _before_request():
        """Run before each request."""
        # Clear previous context
        TenantContext.clear()

        # Extract tenant from various sources (priority order):
        # 1. X-Tenant-ID header (explicit API call)
        # 2. Subdomain (UI domain-based)
        # 3. JWT token claims (authenticated user)
        # 4. OIDC claims (single sign-on)
        tenant = TenantMiddleware._extract_tenant()
        if tenant:
            TenantContext.set_tenant(tenant)
            g._tenant_id = tenant.id
            g._tenant_slug = tenant.slug

            # Extract user if authenticated
            user = TenantMiddleware._extract_user()
            if user:
                TenantContext.set_user(user)

    @staticmethod
    def _extract_tenant():
        """
        Extract tenant from various sources:
        1. X-Tenant-ID header (for API)
        2. Subdomain (for UI)
        3. JWT token claims (for authenticated user)
        4. OIDC claims (single sign-on)
        """
        # Method 1: Explicit header (for API)
        tenant_id = request.headers.get('X-Tenant-ID')
        if tenant_id:
            try:
                tenant_id = int(tenant_id)
                # Direct database query without importing TenantMember
                from backend.core.models import Tenant as TM
                return TM.query.filter_by(id=tenant_id, is_active=True).first()
            except (ValueError, TypeError, Exception) as e:
                logger.debug(f"Header tenant extraction failed: {e}")
                pass

        # Method 2: Subdomain (for UI)
        host = request.host
        if host and '.' in host and not host.startswith('localhost'):
            parts = host.split('.')
            if len(parts) >= 2:
                subdomain = parts[0]
                if subdomain not in ('www', 'api', 'admin', 'app'):
                    # Direct database query
                    from backend.core.models import Tenant as TM
                    return TM.query.filter_by(slug=subdomain, is_active=True).first()

        # Method 3: From JWT if user is logged in
        try:
            if verify_jwt_in_request(optional=True):
                from flask_jwt_extended import get_jwt_identity
                userId = get_jwt_identity()
                if userId:
                    # Direct database query without importing TenantMember
                    from backend.core.models import Tenant as TM, User
                    user = User.query.get(int(userId))
                    if user:
                        if user.tenant:
                            return user.tenant
                        # Note: TenantMember import avoided to prevent circular deps
                        # Fallback handled by application logic
        except Exception as e:
            logger.debug(f"JWT tenant extraction failed: {e}")

        # Method 4: OIDC claims (single sign-on)
        try:
            # Try to get JWT claims
            from flask_jwt_extended import get_jwt_claims
            claims = get_jwt_claims()
            tenant_id = claims.get('tenant_id')
            tenant_slug = claims.get('tenant_slug')
            if tenant_id:
                # Direct database query
                from backend.core.models import Tenant as TM
                return TM.query.filter_by(id=int(tenant_id), is_active=True).first()
        except Exception as e:
            logger.debug(f"OIDC tenant extraction failed: {e}")

        return None

    @staticmethod
    def _extract_user():
        """Extract current user from JWT."""
        try:
            from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
            verify_jwt_in_request(optional=True)
            userId = get_jwt_identity()
            if userId:
                # Direct database query
                from backend.core.models import User
                return User.query.get(int(userId))
        except Exception:
            pass
        return None

    @staticmethod
    def _after_request(response):
        """Run after each request."""
        tenant_id = getattr(g, '_tenant_id', None)
        tenant_slug = getattr(g, '_tenant_slug', None)
        if tenant_id:
            response.headers['X-Tenant-ID'] = str(tenant_id)
        if tenant_slug:
            response.headers['X-Tenant-Slug'] = tenant_slug
        return response


def setup_tenant_middleware(app):
    """Setup function for tenant middleware."""
    TenantMiddleware.init_app(app)
