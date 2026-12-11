"""ERPSeed business modules.

Each subpackage is an independent module with its own ``manifest.yaml``.
The kernel registry (``backend.app.module_registry``) discovers, validates and
orders these modules. The target architecture forbids direct imports between
modules unless the dependency is declared in the manifest; residual direct
imports are being removed incrementally.
"""
