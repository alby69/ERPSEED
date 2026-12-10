"""Tests for built-in consumers on the single bus + processed_event idempotency."""

import json

import pytest

from backend.core.models.audit import AuditLog
from backend.extensions import cache, db
from backend.kernel.event_bus import DomainEvent
from backend.modules.outbox.application.consumers import (
    CONSUMER_AUDIT,
    CONSUMER_CACHE,
    CONSUMER_WEBHOOK,
    CONSUMER_WORKFLOW,
    audit_consumer,
    register_core_consumers,
    run_once,
)
from backend.modules.outbox.infrastructure.models import ProcessedEvent
from backend.shared.events.event_bus import get_event_bus


def test_run_once_marks_processed_event(app):
    with app.app_context():
        calls = []
        event = DomainEvent(event_type="sales_order.confirmed", payload={}, event_id="evt-1", tenant_id=1)

        assert run_once("test_consumer", event, lambda e: calls.append(e.event_id)) is True
        assert run_once("test_consumer", event, lambda e: calls.append(e.event_id)) is False

        assert calls == ["evt-1"]
        marker = ProcessedEvent.query.filter_by(event_id="evt-1", consumer="test_consumer").one()
        assert marker.event_type == "sales_order.confirmed"
        assert marker.tenant_id == 1


def test_same_event_id_is_isolated_per_consumer(app):
    with app.app_context():
        event = DomainEvent(event_type="x", payload={}, event_id="evt-shared")

        run_once("a", event, lambda e: None)
        run_once("b", event, lambda e: None)

        consumers = {row.consumer for row in ProcessedEvent.query.filter_by(event_id="evt-shared").all()}
        assert {"a", "b"} <= consumers


def test_failed_handler_does_not_mark_processed(app):
    with app.app_context():
        event = DomainEvent(event_type="x", payload={}, event_id="evt-fail")

        def boom(e):
            raise RuntimeError("boom")

        with pytest.raises(RuntimeError):
            run_once("test_consumer", event, boom)

        db.session.rollback()
        assert ProcessedEvent.query.filter_by(event_id="evt-fail", consumer="test_consumer").count() == 0

        calls = []
        assert run_once("test_consumer", event, lambda e: calls.append(1)) is True
        assert calls == [1]


def test_events_without_event_id_are_always_processed(app):
    with app.app_context():
        calls = []
        event = DomainEvent(event_type="x", payload={}, event_id="")
        run_once("test_consumer", event, lambda e: calls.append(1))
        run_once("test_consumer", event, lambda e: calls.append(1))
        assert len(calls) == 2


def test_core_consumers_are_registered(app):
    with app.app_context():
        # create_app already registered; reset + re-register to inspect names.
        from backend.shared.events.event_bus import reset_event_bus

        bus = reset_event_bus()
        register_core_consumers(bus)
        handlers = bus._handlers["*"]
        assert len(handlers) == 4  # webhook + workflow + audit + cache


def test_webhook_trigger_publishes_once_on_the_single_bus(app, monkeypatch):
    from backend.modules.automation.infrastructure.models import WebhookEndpoint, WebhookEvent

    with app.app_context():
        endpoint = WebhookEndpoint(
            name="all",
            url="http://example.com/hook",
            secret="s" * 32,
            is_active=True,
        )
        endpoint.set_events([WebhookEvent.ALL])
        db.session.add(endpoint)
        db.session.commit()

        deliveries = []
        from backend.core.services.webhook_service import WebhookService

        monkeypatch.setattr(
            WebhookService,
            "_deliver_webhook",
            staticmethod(lambda ep, event, payload: deliveries.append((ep.id, event, payload))),
        )

        from backend.webhook_triggers import trigger_webhook

        trigger_webhook("user.created", {"id": 1})

        assert len(deliveries) == 1
        assert deliveries[0][1] == "user.created"
        assert deliveries[0][2]["data"] == {"id": 1}
        assert ProcessedEvent.query.filter_by(consumer=CONSUMER_WEBHOOK).count() == 1


def test_workflow_consumer_triggers_matching_workflows(app, monkeypatch):
    from backend.modules.automation.infrastructure.models import Workflow
    from backend.modules.automation.services.workflow_executor import WorkflowEngine

    with app.app_context():
        workflow = Workflow(name="w", trigger_event="user.created", is_active=True)
        db.session.add(workflow)
        db.session.commit()
        workflow_id = workflow.id

        runs = []
        monkeypatch.setattr(
            WorkflowEngine,
            "run",
            staticmethod(lambda wf_id, event, data, projectId=None: runs.append((wf_id, event, data))),
        )

        get_event_bus().publish(DomainEvent(event_type="user.created", payload={"id": 1}))

        assert runs == [(workflow_id, "user.created", {"id": 1})]
        assert ProcessedEvent.query.filter_by(consumer=CONSUMER_WORKFLOW).count() == 1


def test_audit_consumer_writes_audit_log(app):
    with app.app_context():
        get_event_bus().publish(
            DomainEvent(
                event_type="sales_order.confirmed",
                payload={"order_id": 9, "tenant_id": 1, "number": "SO-9"},
                tenant_id=1,
                actor={"id": 4, "type": "user"},
            )
        )

        log = AuditLog.query.one()
        assert log.action == "confirmed"
        assert log.resource_type == "sales_order"
        assert log.resource_id == 9
        assert log.userId == 4
        assert json.loads(log.changes)["order_id"] == 9
        assert ProcessedEvent.query.filter_by(consumer=CONSUMER_AUDIT).count() == 1


def test_audit_consumer_skips_events_without_tenant(app):
    with app.app_context():
        get_event_bus().publish(DomainEvent(event_type="user.created", payload={"id": 1}))
        assert AuditLog.query.count() == 0
        # The consumer still marks the event processed (it considered it).
        assert ProcessedEvent.query.filter_by(consumer=CONSUMER_AUDIT).count() == 1


def test_audit_consumer_rejects_tenantless_events_when_configured(app):
    with app.app_context():
        app.config["AUDIT_TENANTLESS_EVENTS"] = "reject"
        event = DomainEvent(event_type="user.created", payload={"id": 1})

        with pytest.raises(ValueError, match="no tenant_id"):
            audit_consumer(event)

        assert AuditLog.query.count() == 0


def test_audit_tenantless_policy_unknown_value_falls_back_to_skip(app, caplog):
    with app.app_context():
        app.config["AUDIT_TENANTLESS_EVENTS"] = "invent-a-tenant"
        event = DomainEvent(event_type="user.created", payload={"id": 1})

        audit_consumer(event)  # no audit, no exception

        assert AuditLog.query.count() == 0
        assert "Unknown AUDIT_TENANTLESS_EVENTS" in caplog.text


def test_cache_invalidation_consumer_clears_cache(app):
    with app.app_context():
        cache.set("probe", "value")
        assert cache.get("probe") == "value"

        get_event_bus().publish(DomainEvent(event_type="product.updated", payload={}))

        assert cache.get("probe") is None
        assert ProcessedEvent.query.filter_by(consumer=CONSUMER_CACHE).count() == 1


def test_duplicate_delivery_is_idempotent(app, monkeypatch):
    from backend.core.services.webhook_service import WebhookService

    with app.app_context():
        deliveries = []
        monkeypatch.setattr(
            WebhookService,
            "_deliver_webhook",
            staticmethod(lambda ep, event, payload: deliveries.append(1)),
        )

        bus = get_event_bus()
        event = DomainEvent(event_type="nothing.matches", payload={}, event_id="dup-1")
        bus.publish(event)
        bus.publish(event)

        for consumer in (CONSUMER_WEBHOOK, CONSUMER_WORKFLOW, CONSUMER_AUDIT, CONSUMER_CACHE):
            assert ProcessedEvent.query.filter_by(event_id="dup-1", consumer=consumer).count() == 1
