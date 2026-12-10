"""Persistence adapters owned by the outbox module."""

from .models import OutboxEvent

__all__ = ["OutboxEvent"]
