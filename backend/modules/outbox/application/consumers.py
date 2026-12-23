"""Built-in consumers on the canonical event bus.

Webhook, Workflow, Audit and cache invalidation are *consumers* of the single
domain event bus. There are no parallel dispatchers: producers emit events (or
relay them through the outbox) and these consumers react. Every consumer is
wrapped in ``run_once`` so re-delivery (at-least-once outbox relay, duplicate
publishes) is harmless: each consumer records ``processed_event(event_id,
consumer)`` once and skips events it has already handled.
"""

import json
import logging
from collections.abc import Callable

from backend.extensions import db
from backend.kernel.event_bus import DomainEvent, EventBus
from backend.modules.outbox.infrastructure.models import ProcessedEvent

logger = logging.getLogger(__name__)

AUDIT_TENANTLESS_SKIP = "skip"
AUDIT_TENANTLESS_REJECT = "reject"
AUDIT_TENANTLESS_POLICIES = (AUDIT_TENANTLESS_SKIP, AUDIT_TENANTLESS_REJECT)

CONSUMER_WEBHOOK = "webhook"
CONSUMER_WORKFLOW = "workflow"
CONSUMER_AUDIT = "audit"
CONSUMER_CACHE = "cache"

WILDCARD_EVENT = "*"


def run_once(
    consumer: str, event: DomainEvent, handler: Callable[[DomainEvent], None]
) -> bool:
    """Run ``handler`` for ``event`` unless ``consumer`` already saw it.

    Returns ``True`` when the handler ran, ``False`` when the event was a
    duplicate. The marker is written only after the handler completes; a
    failing handler leaves the event unprocessed so it can be retried.
    """
    session = db.session
    event_id = getattr(event, "event_id", None)

    if not event_id:
        handler(event)
        return True

    already_processed = (
        session.query(ProcessedEvent)
        .filter_by(event_id=event_id, consumer=consumer)
        .first()
    )
    if already_processed:
        logger.info("Skipping duplicate event %s for consumer %s", event_id, consumer)
        return False

    handler(event)

    session.add(
        ProcessedEvent(
            event_id=event_id,
            consumer=consumer,
            event_type=getattr(event, "event_type", None),
            tenant_id=_tenant_id(event),
        )
    )
    try:
        session.commit()
    except Exception:
        session.rollback()
        # A concurrent delivery may have inserted the marker first; the
        # consumer-side effects are idempotent by contract, don't re-raise a
        # duplicate. Re-raise anything else.
        concurrent = (
            session.query(ProcessedEvent)
            .filter_by(event_id=event_id, consumer=consumer)
            .first()
        )
        if concurrent:
            return False
        raise

    return True


def _payload(event: DomainEvent) -> dict:
    payload = getattr(event, "payload", None)
    return payload if isinstance(payload, dict) else {"payload": payload}


def _tenant_id(event: DomainEvent) -> int | None:
    tenant_id = getattr(event, "tenant_id", None)
    if tenant_id is None:
        tenant_id = _payload(event).get("tenant_id")
    try:
        return int(tenant_id) if tenant_id is not None else None
    except (TypeError, ValueError):
        return None


def _audit_tenantless_policy() -> str:
    """Policy for events without tenant.

    ``skip`` (default): log + no audit row; ``reject``: fail the consumer so
    the event is not marked processed. In both cases tenantless events are
    never written with a made-up tenant id because ``audit_logs.tenant_id`` is
    non-nullable and foreign-keyed. Deployments that want no audit for
    system-level events should keep ``skip``; deployments that want tenant
    coverage enforced should use ``reject``.
    """
    policy = AUDIT_TENANTLESS_SKIP
    try:
        from flask import current_app

        if current_app:
            policy = current_app.config.get("AUDIT_TENANTLESS_EVENTS", policy)
    except RuntimeError:
        policy = AUDIT_TENANTLESS_SKIP

    if policy not in AUDIT_TENANTLESS_POLICIES:
        logger.warning("Unknown AUDIT_TENANTLESS_EVENTS=%r; using skip", policy)
        return AUDIT_TENANTLESS_SKIP
    return policy


def _project_id(event: DomainEvent) -> int | None:
    payload = _payload(event)
    raw = payload.get("projectId", payload.get("project_id"))
    try:
        return int(raw) if raw is not None else None
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------------
# Consumer: webhook
# ---------------------------------------------------------------------------
def webhook_consumer(event: DomainEvent) -> None:
    from backend.core.services.webhook_service import WebhookService

    WebhookService.trigger_event(event.event_type, _payload(event), async_mode=True)


# ---------------------------------------------------------------------------
# Consumer: workflow
# ---------------------------------------------------------------------------
def workflow_consumer(event: DomainEvent) -> None:
    from backend.modules.automation.services.workflow_service import WorkflowService

    WorkflowService.trigger_event(
        event.event_type, _payload(event), projectId=_project_id(event)
    )


# ---------------------------------------------------------------------------
# Consumer: audit
# ---------------------------------------------------------------------------
_ACTION_BY_SUFFIX = {
    "created": "create",
    "updated": "update",
    "deleted": "delete",
    "delete": "delete",
    "create": "create",
    "update": "update",
}


def audit_consumer(event: DomainEvent) -> None:
    from backend.core.models.audit import AuditLog

    tenant_id = _tenant_id(event)
    if tenant_id is None:
        policy = _audit_tenantless_policy()
        logger.warning(
            "Audit consumer cannot persist tenantless event %s; policy=%s",
            event.event_type,
            policy,
        )
        if policy == AUDIT_TENANTLESS_REJECT:
            raise ValueError(f"Event '{event.event_type}' has no tenant_id")
        return

    payload = _payload(event)
    event_type = event.event_type or "unknown"

    suffix = event_type.rsplit(".", 1)[-1] if "." in event_type else event_type
    action = _ACTION_BY_SUFFIX.get(suffix, suffix)

    resource_type = event_type.split(".", 1)[0] if "." in event_type else "event"
    aggregate = payload.get("model") or payload.get("aggregate") or resource_type

    resource_id = None
    for key in ("resource_id", "order_id", "record_id", "id", "entity_id"):
        value = payload.get(key)
        if value is None:
            continue
        try:
            resource_id = int(value)
            break
        except (TypeError, ValueError):
            continue

    user_id = None
    actor = getattr(event, "actor", None) or {}
    if isinstance(actor, dict):
        raw_user_id = actor.get("id") or actor.get("userId") or actor.get("user_id")
        try:
            user_id = int(raw_user_id) if raw_user_id is not None else None
        except (TypeError, ValueError):
            user_id = None
    if user_id is None:
        raw_user_id = payload.get("userId") or payload.get("user_id")
        try:
            user_id = int(raw_user_id) if raw_user_id is not None else None
        except (TypeError, ValueError):
            user_id = None

    log = AuditLog(
        tenant_id=tenant_id,
        userId=user_id,
        action=action[:50],
        resource_type=str(aggregate)[:50],
        resource_id=resource_id,
        changes=json.dumps(payload, default=str),
        status="success",
    )
    db.session.add(log)
    db.session.commit()


# ---------------------------------------------------------------------------
# Consumer: cache invalidation
# ---------------------------------------------------------------------------
def cache_invalidation_consumer(event: DomainEvent) -> None:
    from backend.extensions import cache

    # Invalidate cache per tenant and resource from event payload
    payload = getattr(event, "payload", {}) or {}
    tenant_id = payload.get("tenant_id")
    model = payload.get("model") or payload.get("entity")
    record_id = payload.get("record_id") or payload.get("id")

    if tenant_id and model and record_id:
        # Invalidate specific resource and list caches
        cache_delete(f"{model.lower()}_detail:{tenant_id}:{record_id}")
        cache_delete(f"{model.lower()}_list:{tenant_id}")
    else:
        # Fallback: clear all cache (for events without tenant/context)
        cache.clear()
# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------
def register_core_consumers(event_bus: EventBus) -> None:
    """Subscribe webhook / workflow / audit / cache consumers to every event."""

    event_bus.subscribe(WILDCARD_EVENT, lambda event: run_once(CONSUMER_WEBHOOK, event, webhook_consumer))
    event_bus.subscribe(WILDCARD_EVENT, lambda event: run_once(CONSUMER_WORKFLOW, event, workflow_consumer))
    event_bus.subscribe(WILDCARD_EVENT, lambda event: run_once(CONSUMER_AUDIT, event, audit_consumer))
    event_bus.subscribe(WILDCARD_EVENT, lambda event: run_once(CONSUMER_CACHE, event, cache_invalidation_consumer))
    logger.info("Core consumers registered (webhook, workflow, audit, cache).")
