"""Scheduled relay CLI for the transactional outbox.

One shot::

    flask outbox-relay

Scheduled (built-in loop; external cron/systemd can equally call one shot)::

    flask outbox-relay --interval 5 --max-runs 100
"""

import time
from typing import Optional

import click
from flask import Flask

from backend.modules.outbox.application.service import get_outbox_service


def relay_once(app: Flask, limit: int = 100) -> int:
    """Run one relay pass, returning the number of events relayed."""
    if limit < 1:
        raise ValueError("limit must be >= 1")

    with app.app_context():
        return get_outbox_service().publish_pending(limit)


def relay_periodically(
    app: Flask,
    interval_seconds: float,
    limit: int = 100,
    max_runs: Optional[int] = None,
) -> int:
    """Relay repeatedly every ``interval_seconds``. Returns runs completed.

    ``max_runs`` bounds the number of relay passes (``None`` = run forever).
    A failed pass is propagated; scheduling supervisors can restart the process.
    """
    if interval_seconds < 0:
        raise ValueError("interval_seconds must be >= 0")
    if max_runs is not None and max_runs < 1:
        raise ValueError("max_runs must be >= 1")

    runs = 0
    while max_runs is None or runs < max_runs:
        relayed = relay_once(app, limit)
        runs += 1
        click.echo(f"Relayed {relayed} event(s)")
        if max_runs is not None and runs >= max_runs:
            break
        if interval_seconds:
            time.sleep(interval_seconds)

    return runs


def register_outbox_cli(app: Flask) -> None:
    @app.cli.command("outbox-relay")
    @click.option("--limit", default=100, show_default=True, help="Max events per pass.")
    @click.option(
        "--interval",
        type=float,
        default=0.0,
        show_default=True,
        help="Seconds between passes. 0 runs a single pass.",
    )
    @click.option(
        "--max-runs",
        type=int,
        default=None,
        help="Stop after N passes (only used with --interval).",
    )
    def outbox_relay(limit: int, interval: float, max_runs: Optional[int]):
        """Relay pending outbox events; schedule externally or use --interval."""
        if limit < 1:
            raise click.BadParameter("limit must be >= 1")
        if interval and interval < 0:
            raise click.BadParameter("interval must be >= 0")
        if max_runs is not None and max_runs < 1:
            raise click.BadParameter("max-runs must be >= 1")

        if interval > 0:
            relay_periodically(app, interval, limit=limit, max_runs=max_runs)
        else:
            relayed = relay_once(app, limit=limit)
            click.echo(f"Relayed {relayed} event(s)")
