"""Adapters bridging module read ports to shared entities.

These adapters live in the composition root because they cross module
boundaries; domain modules depend only on their local read protocols.
"""


class SoggettoReader:
    """Generic reader for Soggetto entities.

    Backed by the entities ``soggetti`` table.
    """

    def __init__(self, model):
        self._model = model

    def exists(self, entity_id: int, tenant_id: int) -> bool:
        customer = self._model.query.filter_by(
            id=entity_id, tenant_id=tenant_id
        ).first()
        return customer is not None


# Convenience wrappers for common use cases
customer_exists = SoggettoReader(Soggetto).exists  # type: ignore
supplier_exists = SoggettoReader(Soggetto).exists  # type: ignore
