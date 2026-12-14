"""Contract tests for versioned event schemas in ``contracts/events/``."""

import ast
import json
import re
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
CONTRACTS_DIR = ROOT / "contracts" / "events"
BACKEND_DIR = ROOT / "backend"

EVENT_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z0-9_]+)+$")

# Events emitted only inside generated scaffolding, not runtime application code.
SCAN_EXCLUSIONS = ("backend/cli/scaffold.py",)

# Ensure all generated/runtime event types discovered in backend have a contract.
def discovered_event_types() -> set[str]:
    event_types: set[str] = set()

    for path in BACKEND_DIR.rglob("*.py"):
        if "__pycache__" in path.parts:
            continue
        relative = path.relative_to(ROOT).as_posix()
        if relative.startswith("backend/tests/") or relative.startswith("backend/shared/events/test_"):
            continue
        if relative in SCAN_EXCLUSIONS:
            continue

        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (SyntaxError, UnicodeDecodeError):
            continue

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                called = ast.unparse(node.func)
                is_super_init = called == "super().__init__"

                if called.endswith("trigger_webhook") or called.endswith("DomainEvent"):
                    first_arg = node.args[0] if node.args else None
                    if isinstance(first_arg, ast.Constant) and isinstance(first_arg.value, str):
                        event_types.add(first_arg.value)
                    for keyword in node.keywords:
                        if keyword.arg == "event_type" and isinstance(keyword.value, ast.Constant):
                            if isinstance(keyword.value.value, str):
                                event_types.add(keyword.value.value)

                if is_super_init:
                    first_arg = node.args[0] if node.args else None
                    if isinstance(first_arg, ast.Constant) and isinstance(first_arg.value, str):
                        event_types.add(first_arg.value)
                    for keyword in node.keywords:
                        if keyword.arg == "event_type" and isinstance(keyword.value, ast.Constant):
                            if isinstance(keyword.value.value, str):
                                event_types.add(keyword.value.value)

            if isinstance(node, ast.keyword) and node.arg == "event_type":
                if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                    event_types.add(node.value.value)

    return {name for name in event_types if EVENT_NAME_RE.fullmatch(name)}


def contract_paths() -> list[Path]:
    return sorted(CONTRACTS_DIR.glob("*@*.json"))


def validate_type(value: Any, expected: str | list[str]) -> bool:
    if isinstance(expected, list):
        return any(validate_type(value, item) for item in expected)
    if expected == "null":
        return value is None
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "boolean":
        return isinstance(value, bool)
    return True


def validate_against_schema(value: Any, schema: dict[str, Any], path: str = "$") -> None:
    if "const" in schema:
        assert value == schema["const"], f"{path}: {value!r} != const {schema['const']!r}"
    if "enum" in schema:
        assert value in schema["enum"], f"{path}: {value!r} not in {schema['enum']!r}"

    expected_type = schema.get("type")
    if expected_type is not None:
        assert validate_type(value, expected_type), f"{path}: {value!r} is not {expected_type}"

    if isinstance(value, dict):
        properties = schema.get("properties", {})
        for key in schema.get("required", []):
            assert key in value, f"{path}: missing required key '{key}'"
        if schema.get("additionalProperties") is False:
            extra = set(value) - set(properties)
            assert not extra, f"{path}: extra keys {sorted(extra)}"
        for key, item in value.items():
            if key in properties:
                validate_against_schema(item, properties[key], f"{path}.{key}")

    if isinstance(value, list) and isinstance(schema.get("items"), dict):
        for index, item in enumerate(value):
            validate_against_schema(item, schema["items"], f"{path}[{index}]")


def test_contracts_directory_exists_and_has_versioned_event_schemas():
    assert CONTRACTS_DIR.is_dir()
    paths = contract_paths()
    assert len(paths) >= 30

    seen = set()
    for path in paths:
        event_type, _, version = path.stem.rpartition("@")
        assert event_type
        assert version.isdigit() and int(version) >= 1
        seen.add((event_type, int(version)))

        contract = json.loads(path.read_text(encoding="utf-8"))
        assert contract["$schema"].startswith("http://json-schema.org/")
        assert contract["$id"].endswith(f"{event_type}@{version}")
        assert contract["x-event-type"] == event_type
        assert contract["x-event-version"] == int(version)
        assert contract["type"] == "object"
        assert isinstance(contract.get("properties"), dict)
        assert isinstance(contract.get("required"), list)
        assert set(contract["required"]) <= set(contract["properties"])

        # Schema nodes have a recognized type / combinator.
        for field_schema in contract["properties"].values():
            assert any(
                key in field_schema
                for key in ("type", "const", "enum", "anyOf", "oneOf", "allOf", "$ref")
            ), field_schema

    versions_by_event: dict[str, set[int]] = {}
    for event_type, version in seen:
        versions_by_event.setdefault(event_type, set()).add(version)
    assert all(1 in versions for versions in versions_by_event.values())


def test_every_statically_published_event_type_has_a_versioned_contract():
    contracts = contract_paths()
    contracted_types = {path.stem.rpartition("@")[0] for path in contracts}
    contracted_types_at_1 = {path.stem.rpartition("@")[0] for path in contracts if path.stem.endswith("@1")}

    published = discovered_event_types()
    missing = sorted(published - contracted_types)
    missing_at_1 = sorted(published - contracted_types_at_1)

    assert not missing, f"Events without any contract: {missing}"
    assert not missing_at_1, f"Events without @1 contract: {missing_at_1}"


def test_domain_event_envelope_matches_spec():
    from backend.kernel.event_bus import DomainEvent

    event = DomainEvent(
        event_type="sales_order.confirmed",
        payload={"order_id": 1},
        tenant_id=1,
        correlation_id="corr",
        causation_id="cause",
        actor={"type": "user", "id": "4"},
    )
    envelope = event.as_dict()

    assert set(envelope) == {
        "id",
        "type",
        "version",
        "tenant_id",
        "occurred_at",
        "correlation_id",
        "causation_id",
        "actor",
        "payload",
    }
    assert envelope["type"] == "sales_order.confirmed"
    assert envelope["version"] == 1


def test_real_domain_event_payloads_match_their_contracts():
    from backend.modules.products.domain import (
        ProductCreatedEvent,
        ProductDeletedEvent,
        ProductLowStockEvent,
        ProductStockChangedEvent,
        ProductUpdatedEvent,
    )
    from backend.modules.purchases.domain import (
        PurchaseOrderCancelledEvent,
        PurchaseOrderConfirmedEvent,
        PurchaseOrderCreatedEvent,
        PurchaseOrderDeletedEvent,
        PurchaseOrderReceivedEvent,
        PurchaseOrderUpdatedEvent,
    )
    from backend.modules.sales.domain import (
        OrderConfirmedEvent,
        SalesOrderCancelledEvent,
        SalesOrderConfirmedEvent,
        SalesOrderCreatedEvent,
        SalesOrderDeletedEvent,
        SalesOrderUpdatedEvent,
    )
    from backend.modules.tax.domain.events import (
        TaxRateCreatedEvent,
        TaxRateDeletedEvent,
        TaxRateUpdatedEvent,
    )

    order = {"number": "SO-1", "customer_id": 1, "total_amount": 12.5, "status": "draft", "lines": []}
    sales_cases = [
        SalesOrderCreatedEvent(1, order, 1),
        SalesOrderUpdatedEvent(1, order, order, 1),
        SalesOrderConfirmedEvent(1, order, 1),
        OrderConfirmedEvent(1, order, 1),
        SalesOrderCancelledEvent(1, order, 1),
        SalesOrderDeletedEvent(1, order, 1),
    ]
    product_cases = [
        ProductCreatedEvent(1, {"name": "P", "code": "P1"}, 1),
        ProductUpdatedEvent(1, {"name": "P"}, {"name": "P2"}, 1),
        ProductDeletedEvent(1, {"name": "P", "code": "P1"}, 1),
        ProductStockChangedEvent(1, 5, 3, "adjust", 1),
        ProductLowStockEvent(1, 3, 5, 1),
    ]
    purchase_order = {"number": "PO-1", "supplier_id": 1, "total_amount": 8, "status": "draft"}
    purchase_cases = [
        PurchaseOrderCreatedEvent(1, purchase_order, 1),
        PurchaseOrderUpdatedEvent(1, purchase_order, purchase_order, 1),
        PurchaseOrderConfirmedEvent(1, purchase_order, 1),
        PurchaseOrderReceivedEvent(1, purchase_order, 1),
        PurchaseOrderDeletedEvent(1, purchase_order, 1),
        PurchaseOrderCancelledEvent(1, purchase_order, 1),
    ]
    tax_cases = [
        TaxRateCreatedEvent(1, {"code": "VAT", "name": "VAT", "rate": 22}, 1),
        TaxRateUpdatedEvent(1, {"rate": 22}, {"rate": 10}, 1),
        TaxRateDeletedEvent(1, {"code": "VAT", "name": "VAT"}, 1),
    ]

    for event in sales_cases + product_cases + purchase_cases + tax_cases:
        contract_name = f"{event.event_type}@{event.version}"
        contract_path = CONTRACTS_DIR / f"{contract_name}.json"
        assert contract_path.exists(), contract_name
        contract = json.loads(contract_path.read_text(encoding="utf-8"))
        validate_against_schema(event.payload, contract, contract_name)


def test_contract_validation_rejects_invalid_payloads():
    contract = json.loads((CONTRACTS_DIR / "product.created@1.json").read_text(encoding="utf-8"))
    with pytest.raises(AssertionError):
        validate_against_schema({"tenant_id": 1}, contract)
    with pytest.raises(AssertionError):
        validate_against_schema(
            {"product_id": "not-int", "tenant_id": 1}, contract
        )
