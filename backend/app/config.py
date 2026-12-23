"""
Application Configuration

Loads configuration from environment variables and module manifests.
"""
import os
from pathlib import Path

basedir = Path(__file__).parent.parent.parent  # backend root


def get_secret_key():
    """Get JWT secret key from environment."""
    return os.environ.get("JWT_SECRET_KEY", "default-secret-key-must-be-at-least-32-chars-long")


def get_database_url():
    """Get database URL from environment."""
    return os.environ.get("DATABASE_URL", "sqlite:///:memory:")


def get_debug_mode():
    """Get debug mode from environment."""
    return os.environ.get("FLASK_DEBUG", "False").lower() == "true"