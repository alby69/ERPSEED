"""Document totals preview API (Fase 7.5: domain calculations stay backend)."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from flask import request
from flask_smorest import Blueprint, abort

from backend.core.services.document_totals import calculate_document_totals

document_totals_bp = Blueprint(
    "document_totals",
    __name__,
    url_prefix="/api/v1/documents",
    description="Document totals preview",
)


def _tenant_id() -> int | None:
    raw = request.headers.get("X-Tenant-ID")
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


def _resolve_tax_rate(tax_id: Any) -> Decimal:
    """Resolve percentage rate for `tax_id`, returning 0 when absent/inactive."""
    if tax_id in (None, ""):
        return Decimal("0")
    try:
        tax_id_int = int(tax_id)
    except (TypeError, ValueError):
        return Decimal("0")

    from backend.modules.tax.infrastructure.models import TaxRate

    query = TaxRate.query.filter_by(id=tax_id_int, is_active=True)
    tenant_id = _tenant_id()
    if tenant_id is not None:
        query = query.filter_by(tenant_id=tenant_id)
    tax_rate = query.first()
    if tax_rate is None:
        return Decimal("0")
    return Decimal(str(tax_rate.rate or 0))


@document_totals_bp.route("/preview-totals", methods=["POST"])
def preview_document_totals():
    """POST `{lines: [...]}`; return canonical totals + per-line breakdown."""
    body = request.get_json(silent=True) or {}
    lines = body.get("lines", [])
    if not isinstance(lines, list):
        abort(400, message="'lines' must be a list")

    try:
        return calculate_document_totals(lines, tax_rate_resolver=_resolve_tax_rate)
    except ValueError as exc:
        abort(400, message=str(exc))
