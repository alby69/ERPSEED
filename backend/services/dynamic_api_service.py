"""Compatibility re-export; canonical service lives in ``dynamic_api``."""

from backend.modules.dynamic_api.services.dynamic_api_service import DynamicApiService

__all__ = ["DynamicApiService"]
