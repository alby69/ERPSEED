# ERPSeed Developer Guide

## Project Overview
ERPSeed is a modular monolith ERP framework built with Flask + Flask-Smorest + SQLAlchemy + React + TanStack Query.

### Architecture Philosophy
- KISS/Unix: Keep it simple, one place for each concept
- DRY: Don't Repeat Yourself - single source of truth
- Verified boundaries: Import linting enforces module boundaries
- Test-first: All features have comprehensive test coverage

### Core Directories

#### backend/
- kernel/: Primitive types (EventBus, DomainEvent, CommandBus, Money, Result, IDs, Clock)
- app/: CompositionRoot, ModuleRegistry, plugin registry, manifest handling
- core/: Cross-cutting infrastructure (middleware, schemas, base models)
- modules/: Individual ERP modules (sales, purchases, products, etc.)
- platform/: Unified CRUD, base services, shared utilities
- extensions.py: Flask extensions initialization
- __init__.py: Application factory create_app()

#### modules/ (individual module example - products/)
modules/products/
├── __init__.py          # execute(command) + service singleton
├── service_api.py       # Entry point: execute(command_data)
├── container.py         # DI Container with register(context)
├── domain/
│   ├── models.py        # Domain models
│   └── events.py        # Domain Events
├── application/
│   ├── commands/        # Command dataclasses
│   ├── handlers.py      # Command/Query handlers
│   └── queries/         # Query dataclasses
├── api/
│   └── rest_api.py      # Flask-Smorest Blueprint
└── infrastructure/
    └── repository.py    # SQLAlchemy Repository

#### manifest.yaml (per module)
name: products
version: 1.0.0
api_version: 1
requires: []  # or list of module names this module depends on
optional: []
provides:
  ports: []
  events: []
consumes:
  events: []
permissions: []
migrations: migrations/
api:
  blueprints:
    - module: backend.modules.products.api

### Step 1: Plan the Module
Define what the module will manage (anagrafica, inventory, sales, etc.)
Decide on the profile type: CRUD or Domain (CQRS)

### Step 2: Scaffold the Module
```bash
python -m backend.cli scaffold_module --name MioModulo --type simple
# or for CQRS:
# python -m backend.cli scaffold_module --name MioModulo --type cqrs
```
The scaffold generates:
- Module directory with all necessary files
- manifest.yaml with proper configuration
- container.py with DI registration
- api.py with blueprint and routes
- Basic CRUD operations with tenant filtering

### Step 2: Configure the Module
1. Edit manifest.yaml to declare:
- Module name and version
- Dependencies (requires, optional)
- API blueprints
- Permissions

### Step 3: Test the Module
```bash
python -m pytest backend/tests/ -x --tb=short -k "products"
```

### Step 3: Register the Module
The module is auto-detected via ModuleRegistry if:
- It has a manifest.yaml in its directory
- The module is discoverable by the module scanner

Manual registration in backend/app/composition.py may be needed for:
- Custom blueprint registration
- Special initialization logic
- Overriding default behavior

### Step 3: Run the Application
# Docker
# docker-compose up -d --build

# Local
# cd backend
# PYTHONPATH=. python run.py
# or
# flask run --host=0.0.0.0 --port=5000

### Module Development Best Practices

#### Import Boundaries (enforced by .importlinter)
- kernel/ never imports app or modules
- domain/ never imports Flask or SQLAlchemy
- platform/ never imports modules
- Violations cause importlinter errors

#### Command Pattern
All modules use the Command pattern:
```python
# Command example
class CreateProductCommand:
    def __init__(self, name: str, code: str, tenant_id: int):
        self.name = name
        self.code = code
        self.tenant_id = tenant_id
    
    def to_payload(self) -> dict:
        return {"name": self.name, "code": self.code}
```

#### Event Pattern
Domain events via the outbox:
```python
# Event example
event = DomainEvent(
    event_type="product.created",
    payload={"name": name, "code": code},
    tenant_id=tenant_id
)
```

#### Tenant Isolation
All models have tenant_id column
RLS via PostgreSQL set_config('app.tenant_id', value, true)
Fail-closed: without tenant, tenant-scoped models fail
Context in contextvars for CLI, consumer, relay

#### API Design
Base: /api/v1/<nome_modulo>
Authentication: Bearer JWT
Tenant: X-Tenant-ID header or JWT claim
Swagger: http://localhost:5000/swagger-ui
Responses: standardized error format with request_id

#### Testing
```bash
# Run full test suite
python -m pytest backend/tests/ --tb=short -q

# Run specific test groups
python -m pytest backend/tests/test_cross_tenant.py --tb=short -q
python -m pytest backend/tests/test_mfa_bypass.py --tb=short -q
python -m pytest backend/tests/test_architecture_fitness.py --tb=short -q
```
