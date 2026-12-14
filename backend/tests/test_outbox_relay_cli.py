"""Tests for the scheduled outbox relay CLI."""

from backend.extensions import db
from backend.kernel.event_bus import DomainEvent
from backend.modules.outbox.application.service import OutboxService
from backend.modules.outbox.cli import relay_once, relay_periodically
from backend.modules.outbox.infrastructure.models import OutboxEvent


def test_relay_once_publishes_pending_and_marks(app):
    service = OutboxService()
    event = DomainEvent(event_type="cli.relay", payload={})
    service.record(event, aggregate="cli")
    db.session.commit()

    relayed = relay_once(app)

    assert relayed == 1
    with app.app_context():
        row = OutboxEvent.query.filter_by(id=event.event_id).one()
        assert row.published_at is not None


def test_flask_outbox_relay_command_is_registered(app):
    with app.app_context():
        service = OutboxService()
        event = DomainEvent(event_type="cli.relay", payload={})
        service.record(event, aggregate="cli")
        db.session.commit()

    result = app.test_cli_runner().invoke(args=["outbox-relay"])

    assert result.exit_code == 0, result.output
    assert "Relayed 1 event(s)" in result.output
    with app.app_context():
        row = OutboxEvent.query.filter_by(id=event.event_id).one()
        assert row.published_at is not None


def test_flask_outbox_relay_limit(app):
    service = OutboxService()
    for i in range(3):
        service.record(DomainEvent(event_type="cli.relay", payload={"i": i}), aggregate="cli")
    db.session.commit()

    result = app.test_cli_runner().invoke(args=["outbox-relay", "--limit", "2"])

    assert result.exit_code == 0, result.output
    assert "Relayed 2 event(s)" in result.output
    with app.app_context():
        pending = OutboxEvent.query.filter_by(published_at=None).count()
        assert pending == 1


def test_relay_periodically_runs_n_passes(app, monkeypatch):
    calls = []

    def fake_relay_once(_app_obj, limit=100):
        calls.append(limit)
        return len(calls)

    monkeypatch.setattr("backend.modules.outbox.cli.relay_once", fake_relay_once)

    runs = relay_periodically(app, interval_seconds=0, limit=5, max_runs=3)

    assert runs == 3
    assert calls == [5, 5, 5]


def test_relay_periodically_schedules_between_runs(app, monkeypatch):
    sleeps = []
    monkeypatch.setattr("backend.modules.outbox.cli.relay_once", lambda app_obj, limit=100: 0)
    monkeypatch.setattr("backend.modules.outbox.cli.time.sleep", lambda seconds: sleeps.append(seconds))

    relay_periodically(app, interval_seconds=2.5, max_runs=3)

    assert sleeps == [2.5, 2.5]  # no sleep after the last run


def test_relay_once_rejects_invalid_limit(app):
    import pytest

    with pytest.raises(ValueError):
        relay_once(app, limit=0)
