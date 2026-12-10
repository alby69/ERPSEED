"""Compatibility exports for lot models during the module migration."""

from backend.modules.lot.infrastructure.models import Lot, SerialNumber

__all__ = ["Lot", "SerialNumber"]
