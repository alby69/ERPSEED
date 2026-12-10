"""Customer read adapter for sales.

Keeps the synchronous read in infrastructure; sales application code depends
only on :class:`CustomerReadPort`.
"""


class SoggettoCustomerReader:
    """CustomerReadPort backed by the entities ``soggetti`` table."""

    def customer_exists(self, customer_id: int, tenant_id: int) -> bool:
        from backend.modules.entities.soggetto import Soggetto

        customer = Soggetto.query.filter_by(
            id=customer_id, tenant_id=tenant_id
        ).first()
        return customer is not None


# Composition-root alias for readability.
CustomerReadAdapter = SoggettoCustomerReader
