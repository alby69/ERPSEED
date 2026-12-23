"""
Application Security

Configures security middleware and tenant context.
"""
from flask import has_request_context, g, request
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request

from backend.core.middleware.tenant_middleware import TenantMiddleware
from backend.core.middleware.rls_setter import init_rls_for_app


def register_security(app):
    """Register security middleware for the Flask application."""
    TenantMiddleware.init_app(app)
    init_rls_for_app(app)