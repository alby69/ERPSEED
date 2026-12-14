"""
Exceptions Package - Custom exceptions for FlaskERP.
"""

from .flaskerp_exceptions import (
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    FlaskERPException,
    NotFoundError,
    ServiceUnavailableError,
    ValidationError,
)

__all__ = [
    "FlaskERPException",
    "NotFoundError",
    "ValidationError",
    "AuthenticationError",
    "AuthorizationError",
    "ConflictError",
    "ServiceUnavailableError",
]
