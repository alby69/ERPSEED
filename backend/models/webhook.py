"""Compatibility exports for webhook models during the module migration."""

from backend.modules.automation.infrastructure.models import (
    WebhookEndpoint,
    WebhookDelivery,
    WebhookEvent,
)

__all__ = [
    "WebhookEndpoint",
    "WebhookDelivery",
    "WebhookEvent",
]
