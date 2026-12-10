"""Canonical backend document totals; frontend only renders results."""

from backend.core.services.document_totals import calculate_document_totals


def test_document_totals_discount_and_vat_per_line_and_document():
    result = calculate_document_totals(
        [
            {"quantity": 1, "unit_price": 100, "discount_percent": 10, "tax_rate": 22},
            {"quantity": 2, "unit_price": 50, "discount_percent": 0, "tax_rate": 22},
        ]
    )

    # Line 1: gross 100 - discount 10 = taxable 90; VAT 19.80; total 109.80
    # Line 2: taxable 100; VAT 22; total 122
    assert result["subtotal"] == 200
    assert result["total_discount_amount"] == 10
    assert result["taxable"] == 190
    assert result["imponibile"] == 190
    assert result["vat"] == 41.8
    assert result["iva"] == 41.8
    assert result["total"] == 231.8
    assert result["totale"] == 231.8
    assert result["line_totals"][0] == {
        "gross": 100,
        "discount": 10,
        "discount_amount": 10,
        "taxable": 90,
        "imponibile": 90,
        "total_price": 90,
        "vat": 19.8,
        "iva": 19.8,
        "tax_amount": 19.8,
        "total": 109.8,
        "totale": 109.8,
        "line_total_price": 109.8,
        "tax_rate": 22.0,
    }


def test_document_totals_discount_without_vat_matches_inline_table_legacy():
    result = calculate_document_totals(
        [{"quantity": 2, "unit_price": 100, "discount_percent": 10, "total_price": 999}]
    )
    assert result["subtotal"] == 200
    assert result["total_discount_amount"] == 20
    assert result["taxable"] == 180
    assert result["total"] == 180
    assert result["line_totals"][0]["total_price"] == 180


def test_document_totals_rounding_half_up():
    result = calculate_document_totals(
        [{"quantity": 1, "unit_price": 1, "discount_percent": 0, "tax_rate": 12.5}]
    )
    assert result["taxable"] == 1
    assert result["vat"] == 0.13
    assert result["total"] == 1.13


def test_document_totals_reject_invalid_values():
    invalid = [
        {"quantity": -1, "unit_price": 1, "discount_percent": 0},
        {"quantity": 1, "unit_price": -1, "discount_percent": 0},
        {"quantity": 1, "unit_price": 1, "discount_percent": 101},
        {"quantity": 1, "unit_price": 1, "tax_rate": -1},
        {"quantity": "x", "unit_price": 1},
    ]
    for line in invalid:
        try:
            calculate_document_totals([line])
        except ValueError:
            pass
        else:
            raise AssertionError(line)


def test_document_totals_tax_id_resolver():
    result = calculate_document_totals(
        [{"quantity": 1, "unit_price": 100, "tax_id": 7}],
        tax_rate_resolver=lambda tax_id: 22 if tax_id == 7 else 0,
    )
    assert result["vat"] == 22
    assert result["total"] == 122


def test_preview_totals_api(client):
    response = client.post(
        "/api/v1/documents/preview-totals",
        json={"lines": [{"quantity": 1, "unit_price": 100, "discount_percent": 10, "tax_rate": 22}]},
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["taxable"] == 90
    assert payload["vat"] == 19.8
    assert payload["total"] == 109.8
    assert payload["line_totals"][0]["total_price"] == 90


def test_preview_totals_api_tax_id_from_tenant(client, app):
    from backend.extensions import db
    from backend.modules.tax.infrastructure.models import TaxRate

    with app.app_context():
        db.session.add(TaxRate(tenant_id=1, code="VAT22", name="VAT 22", rate=22, is_active=True))
        db.session.commit()
        tax_id = TaxRate.query.filter_by(code="VAT22").one().id

    response = client.post(
        "/api/v1/documents/preview-totals",
        json={"lines": [{"quantity": 1, "unit_price": 100, "tax_id": tax_id}]},
        headers={"X-Tenant-ID": "1"},
    )

    assert response.status_code == 200
    assert response.get_json()["total"] == 122


def test_preview_totals_api_rejects_invalid_lines(client):
    response = client.post(
        "/api/v1/documents/preview-totals",
        json={"lines": [{"quantity": -1, "unit_price": 10, "discount_percent": 0}]},
    )
    assert response.status_code == 400
