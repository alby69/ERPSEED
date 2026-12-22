# mypy: disable-error-code="var-annotated"
"""Synchronous read ports for sales (SPEC-05)."""

from backend.extensions import db
from backend.modules.sales.application.commands import CreateSalesOrderCommand
from backend.modules.sales.application.handlers import CreateSalesOrderHandler
from backend.modules.sales.application.ports import CustomerReadPort
from backend.modules.sales.infrastructure.customer import SoggettoCustomerReader
from backend.modules.sales.infrastructure.repository import SalesOrderRepository
from backend.modules.sales.service_api import get_sales_service


class FakeCustomerReader:
    def __init__(self, exists: bool = True):
        self.exists = exists
        self.calls = []

    def customer_exists(self, customer_id: int, tenant_id: int) -> bool:
        self.calls.append((customer_id, tenant_id))
        return self.exists


def test_customer_read_port_is_a_protocol_and_adapter_matches(app):
    reader = SoggettoCustomerReader()
    assert isinstance(reader, CustomerReadPort)


def test_create_order_uses_injected_customer_read_port(app):
    reader = FakeCustomerReader(exists=True)
    handler = CreateSalesOrderHandler(
        repository=SalesOrderRepository(db), customer_reader=reader
    )

    command = CreateSalesOrderCommand(
        tenant_id=1,
        number="SO-PORT-1",
        customer_id=99,
        lines=[{"product_id": 1, "quantity": 1, "unit_price": 5}],
    )
    result = handler.handle(command)

    assert result.success, result
    assert reader.calls == [(99, 1)]


def test_create_order_rejects_missing_customer_from_port(app):
    reader = FakeCustomerReader(exists=False)
    handler = CreateSalesOrderHandler(
        repository=SalesOrderRepository(db), customer_reader=reader
    )

    result = handler.handle(
        CreateSalesOrderCommand(tenant_id=1, number="SO-PORT-2", customer_id=42)
    )

    assert not result.success
    assert result.error == "Customer not found"
    assert reader.calls == [(42, 1)]


def test_soggetto_reader_finds_customer(app):
    from backend.modules.entities.soggetto import Soggetto

    db.session.add(Soggetto(tenant_id=1, nome="Mario", cognome="Rossi"))
    db.session.commit()

    reader = SoggettoCustomerReader()
    assert reader.customer_exists(1, 1)
    assert not reader.customer_exists(999, 1)


def test_composition_root_injects_customer_reader(app):
    service = get_sales_service()
    assert isinstance(service.customer_reader, SoggettoCustomerReader)
