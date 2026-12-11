"""Adapters bridging module read ports to shared entities.

These adapters live in the composition root because they cross module
boundaries; domain modules depend only on their local read protocols.
"""


class SoggettoCustomerReader:
    """CustomerReadPort backed by the entities ``soggetti`` table."""

    def customer_exists(self, customer_id: int, tenant_id: int) -> bool:
        from backend.modules.entities.soggetto import Soggetto

        customer = Soggetto.query.filter_by(
            id=customer_id, tenant_id=tenant_id
        ).first()
        return customer is not None


class SoggettoSupplierReader:
    """SupplierReadPort backed by the entities ``soggetti`` table."""

    def supplier_exists(self, supplier_id: int, tenant_id: int) -> bool:
        from backend.modules.entities.soggetto import Soggetto

        supplier = Soggetto.query.filter_by(
            id=supplier_id, tenant_id=tenant_id
        ).first()
        return supplier is not None
