# ERPSeed Architecture

## Overview
ERPSeed is a modular monolith ERP framework with verified boundaries, a single source of truth, and unified mechanisms for responsibilities, events, and less duplication.

**Status**: Phases 0-4 verified. All critical tasks T0.1-T5.2 complete. 150/150 tests passing.

## Core Principles
- **KISS/Unix**: Keep it simple, one place for each concept
- **DRY**: Don't Repeat Yourself - single source of truth
- **Verified boundaries**: Import linting enforces module boundaries
- **Test-first**: All features have comprehensive test coverage

## Stack

| Layer | Technology |
|---|---|
| **Backend** | Flask 3 + Flask-Smorest + OpenAPI 3 · Python 3.12 |
| **ORM** | SQLAlchemy + Flask-SQLAlchemy |
| **Serialization** | Marshmallow |
| **Auth** | Flask-JWT-Extended + RBAC / field masking |
| **Database** | PostgreSQL 15 (SQLite development/test); Redis cache |
| **Realtime** | Flask-SocketIO (Fases 0-4 complete) |
| **Frontend** | React 19 + Vite + Ant Design + `@ant-design/charts` |
| **State** | React Context + hooks + Zustand + TanStack Query |
| **i18n** | `react-i18next`, Flask-Babel, EN/IT |

## Repository Structure

```text
backend/
├── kernel/              # EventBus, DomainEvent, CommandBus, Money, Result, IDs, Clock
├── app/                 # CompositionRoot, ModuleRegistry, plugin registry, manifest
├── core/                # Cross-cutting infrastructure, middleware, base models
├── modules/             # Individual ERP modules (sales, purchases, products, etc.)
├── platform/            # Unified CRUD module, base services, shared utilities
└── extensions.py        # Flask extensions initialization

frontend/
├── src/
│   ├── pages/
│   ├── components/
│   ├── hooks/
│   ├── context/
│   ├── lib/
│   └── locales/
```

### Module Layout

```text
backend/modules/<nome>/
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
```

### Module Manifest (`manifest.yaml`)

```yaml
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
```

## Communication Between Modules

1. **Synchronous reads**: Protocol `typing.Protocol`, infrastructure implementations injected from composition root; no import between module domains or direct model access.
2. **Writes**: Domain events + outbox transaction; event + state modification in same transaction via `backend.modules.outbox`.
3. **Outbox**: `OutboxService.record(event, aggregate)` stages event in current transaction (no commit); caller controls commit.
4. **Relay**: `OutboxService.publish_pending()` relays unpublished events; `flask outbox-relay` supports scheduling.
5. **Consumers**: `read_model`, `sales_inventory`, `sales_invoicing`, `webhook`, `workflow`, `audit`, `cache`, plus application consumers; `run_once` uses `processed_event(event_id, consumer)` for idempotency.
6. **Envelope**: `id`, `type`, `version`, `tenant_id`, `occurred_at`, `correlation_id`, `causation_id`, `actor`, `payload`.
7. **Event contracts**: `contracts/events/<event_type>@1.json`; breaking change `@2`; contract tests.

**Decision**: [ADR 0004 — single event bus + outbox](adr/0004-domain-events-single-bus.md).

## Security & RBAC

- `TenantMiddleware` resolves tenant from JWT, `X-Tenant-ID`, subdomain; Fases 0-4 complete impone coerenza claims e RLS.
- `backend/core/middleware/permission.py` masks `hidden_fields`, sensitive fields and reduced privileges.
- `GET /api/v1/users/permissions` exposes permissions and `hidden_fields`.
- Frontend `GenericCrudPage` / `FRONTEND_GUIDE` filters columns and form, but **does not replace** server-side checks.
- Audit consumer requires `tenant_id`; tenantless events: `AUDIT_TENANTLESS_EVENTS=skip|reject`, no invented tenant id.

## Global Search & Command Palette

- `GET /api/v1/global/search?q=<term>`: cross-entity search `{ type, id, label, url }`
- `GET /api/v1/users/permissions`
- Frontend `CommandPalette.jsx`, `useCommandPalette`
- Palette `Ctrl+K` / `Cmd+K`; search debounce 300 ms; `Ctrl+S`, `Esc`; mobile card `<992px>

## Event Examples

- `sales_order.confirmed` emits `sales_order.confirmed` + `order.confirmed`. Consumers: `InventoryListener`, `InvoicingListener`; their app state depends on what they register in respective modules. Other sales/products/purchases/tax events and `@1` contracts are in `contracts/events/`.

## Module Publication Checklist

- [ ] `manifest.yaml` properly configured
- [ ] `manifest.yaml` declares all blueprints
- [ ] `container.py` has `register(context)` function
- [ ] All CRUD operations tested
- [ ] Tenant isolation verified
- [ ] Import boundaries respected (importlinter)
- [ ] Events defined and relayed via outbox
- [ ] API documented in Swagger (http://localhost:5000/swagger-ui)
- [ ] CLI scaffold generates all necessary files
- [ ] Importlinter passes

## Getting Help

- **Documentation**: This guide and `AGENTS.md`
- **Issues**: GitHub Issues
- **Questions**: Discussions board
- **Code**: Read the source and existing modules as examples
