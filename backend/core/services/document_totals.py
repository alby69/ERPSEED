"""Canonical document totals shared by sales/purchases/invoicing previews."""

from __future__ import annotations

from collections.abc import Callable
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any

CENT = Decimal("0.01")
ZERO = Decimal("0")
HUNDRED = Decimal("100")


def decimal_value(value: Any, default: Decimal = ZERO) -> Decimal:
    if value is None or value == "":
        return default
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError(f"Invalid decimal value: {value!r}") from exc


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def money_number(value: Decimal) -> float:
    return float(money(value))


def calculate_document_totals(
    lines: list[dict[str, Any]],
    tax_rate_resolver: Callable[[Any], Decimal | int | float | str | None] | None = None,
) -> dict[str, Any]:
    """Calculate document totals from raw lines; no frontend domain logic.

    Per-line policy (explicit, Fase 7.5 preview; Fase 9 will shared Money):
    - `gross = quantity * unit_price`
    - `discount = gross * discount_percent / 100`
    - `taxable = gross - discount` (imponibile di riga)
    - `vat = taxable * tax_rate / 100` (IVA di riga; `tax_rate` percentage)
    - `line_total = taxable + vat`
    - line `total_price` remains taxable for compatibility
    - per-line amounts are rounded to 2 decimals with ROUND_HALF_UP;
      document totals are sums of rounded line amounts.
    - `tax_rate` per line overrides `tax_rate_percent` / `vat_rate`; otherwise
      `tax_id` is resolved through `tax_rate_resolver`, default 0.
    """
    rendered_lines: list[dict[str, Any]] = []
    subtotal = ZERO
    discount_total = ZERO
    taxable_total = ZERO
    vat_total = ZERO
    total = ZERO

    for raw_line in lines:
        if not isinstance(raw_line, dict):
            raise ValueError("Each line must be an object")

        quantity = decimal_value(raw_line.get("quantity", 0))
        unit_price = decimal_value(raw_line.get("unit_price", 0))
        discount_percent = decimal_value(raw_line.get("discount_percent", raw_line.get("discount", 0)))

        if quantity < 0:
            raise ValueError("quantity cannot be negative")
        if unit_price < 0:
            raise ValueError("unit_price cannot be negative")
        if discount_percent < 0 or discount_percent > HUNDRED:
            raise ValueError("discount_percent must be between 0 and 100")

        if raw_line.get("tax_rate") is not None:
            tax_rate = decimal_value(raw_line.get("tax_rate"))
        elif raw_line.get("tax_rate_percent") is not None:
            tax_rate = decimal_value(raw_line.get("tax_rate_percent"))
        elif raw_line.get("vat_rate") is not None:
            tax_rate = decimal_value(raw_line.get("vat_rate"))
        elif raw_line.get("tax_id") is not None and tax_rate_resolver is not None:
            tax_rate = decimal_value(tax_rate_resolver(raw_line.get("tax_id")), default=ZERO)
        else:
            tax_rate = ZERO

        if tax_rate < 0:
            raise ValueError("tax_rate cannot be negative")

        gross = money(quantity * unit_price)
        discount = money(gross * discount_percent / HUNDRED)
        taxable = money(gross - discount)
        vat = money(taxable * tax_rate / HUNDRED)
        line_total = money(taxable + vat)

        subtotal += gross
        discount_total += discount
        taxable_total += taxable
        vat_total += vat
        total += line_total

        rendered_lines.append(
            {
                "gross": money_number(gross),
                "discount": money_number(discount),
                "discount_amount": money_number(discount),
                "taxable": money_number(taxable),
                "imponibile": money_number(taxable),
                "total_price": money_number(taxable),
                "vat": money_number(vat),
                "iva": money_number(vat),
                "tax_amount": money_number(vat),
                "total": money_number(line_total),
                "totale": money_number(line_total),
                "line_total_price": money_number(line_total),
                "tax_rate": float(tax_rate),
            }
        )

    return {
        "subtotal": money_number(subtotal),
        "total_discount_amount": money_number(discount_total),
        "discount": money_number(discount_total),
        "taxable": money_number(taxable_total),
        "taxable_amount": money_number(taxable_total),
        "imponibile": money_number(taxable_total),
        "vat": money_number(vat_total),
        "tax_amount": money_number(vat_total),
        "iva": money_number(vat_total),
        "total": money_number(total),
        "total_amount": money_number(total),
        "grand_total": money_number(total),
        "totale": money_number(total),
        "line_totals": rendered_lines,
    }
