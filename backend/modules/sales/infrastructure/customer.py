"""Customer read adapter for sales.

The cross-module adapter lives in the composition root. This module keeps the
historical import path as a re-export; sales application code depends only on
:class:`CustomerReadPort`.
"""

from backend.app.customer_adapters import SoggettoCustomerReader

# Composition-root alias for readability.
CustomerReadAdapter = SoggettoCustomerReader

__all__ = ["CustomerReadAdapter", "SoggettoCustomerReader"]
