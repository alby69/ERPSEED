# Architettura ERPSeed

> [Documentazione](INDEX.md) · [Getting Started](GETTING_STARTED.md) · [Roadmap](ROADMAP.md)

## Panoramica

ERPSeed è un **monolite modulare** con backend Flask e frontend React. La Fase 7 è orientata a confini verificati, unica fonte per concetti, unico meccanismo per responsabilità, eventi di dominio e meno duplicazioni.

Funzioni principali:
- Multi-tenancy e RBAC / field-level permissions (RLS database tracciata in Fase 8)
- CQRS per moduli; repository infrastrutturali proprietari; query sincrone e eventi per scritture
- Builder low-code, scaffolding e Dynamic API; `backend.schema` + `erpseed schema apply`, Fase 7.4, shared renderer, custom per-tenant
- Bus eventi unico + outbox transazionale + consumer idempotenti
- Workflow, webhook, audit, cache invalidation, AI / AgentMesh
- Moduli ERP standard; plugin di modulo opzionale; marketplace senza secondo meccanismo di estensione

## Stack

| Layer | Tecnologia |
|-------|------------|
| Backend | Flask 3 + Flask-Smorest + OpenAPI 3 · Python 3.12 |
| ORM | SQLAlchemy + Flask-SQLAlchemy |
| Serialization | Marshmallow |
| Auth | Flask-JWT-Extended + RBAC / field masking |
| Database | PostgreSQL 15 (SQLite sviluppo/test); Redis cache |
| Realtime | Flask-SocketIO (migrazione runtime eventlet in Fase 8.9) |
| Frontend | React 19 + Vite + Ant Design + `@ant-design/charts` |
| State | React Context + hooks + Zustand + TanStack Query |
| i18n | `react-i18next`, Flask-Babel, EN/IT |

## Struttura repository

```text
backend/
├── __init__.py          # app factory create_app
├── extensions.py
├── kernel/              # EventBus, DomainEvent, CommandBus, Money, Result, IDs, Clock
├── app/                 # CompositionRoot, ModuleRegistry, plugin registry, manifest
├── core/                # infrastruttura trasversale, middleware, schemi, modelli base
├── modules/
│   ├── sales/
│   ├── purchases/
│   ├── products/
│   ├── inventory/
│   ├── accounting/
│   ├── outbox/
│   ├── automation/
│   ├── ai/
│   └── ...
└── seeds/

contracts/events/        # JSON Schema per eventi pubblici versionati <type>@1
docs/adr/                # decisioni architetturali
frontend/src/
├── pages/
├── components/
├── hooks/
├── context/
├── lib/
└── locales/
```

### Layout moduli

```text
backend/modules/<nome>/
├── __init__.py
├── manifest.yaml          # per moduli conforme registro; legacy può non averlo
├── service_api.py         # adapter comandi/query, quando presente
├── application/
│   ├── commands/
│   ├── queries/
│   ├── handlers.py
│   └── ports.py           # Protocol per letture sincrone / servizi
├── domain/
│   ├── models.py
│   └── events.py
├── infrastructure/
│   ├── models.py          # modelli SQLAlchemy di proprietà del modulo
│   └── repository.py
├── api/                   # route Flask-Smorest
├── migrations/            # per moduli che lo prevedono
└── plugin.py              # opzionale, lifecycle plugin di modulo
```

**Rimossi e vietati:** `backend/models/`, `backend/models.py`, `backend/plugins/`, bus eventi paralleli, plugin legacy `backend.plugins`. Lifecycle legacy usa `backend.app.plugin_registry`, non un secondo registro.

**Caricamento moduli.** `ModuleRegistry` legge i manifest, valida dipendenze/versioni e stato `backend/instance/modules.yaml`. Il `CompositionRoot` registra solo i blueprint dichiarati in `api.blueprints` dei moduli abilitati, in ordine topologico; listener e `plugin.py` opzionali seguono lo stesso stato. Nessun blueprint di modulo va aggiunto a `backend/__init__.py`.

## Comunicazione tra moduli

1. Letture sincrone: porte `typing.Protocol`, implementazioni infrastructure iniettate dal composition root; niente import tra moduli di dominio o accesso ai modelli altrui.
2. Scritture: eventi `DomainEvent`; evento + modifica di stato nella stessa transazione tramite `backend.modules.outbox`.
3. `OutboxService.record(event, aggregate)` aggiunge `outbox_event` senza commit; il caller committe una sola volta.
4. `OutboxService.publish_pending()` relay eventi `published_at IS NULL`; `flask outbox-relay` supporta schedulazione.
5. Consumer `read_model`, `sales_inventory`, `sales_invoicing`, `webhook`, `workflow`, `audit`, `cache`, più consumer applicativi; `run_once` usa `processed_event(event_id, consumer)`.
6. Envelope: `id`, `type`, `version`, `tenant_id`, `occurred_at`, `correlation_id`, `causation_id`, `actor`, `payload`.
7. Contratti eventi: `contracts/events/<event_type>@1.json`; breaking change `@2`; test di contratto.

Decisione: [ADR 0004 — eventi su un unico bus + outbox](adr/0004-domain-events-single-bus.md).

## Security & RBAC

- `TenantMiddleware` risolve tenant da JWT, header `X-Tenant-ID`, sottodominio; Fase 8 impone coerenza claim e RLS.
- `backend/core/middleware/permission.py` maschera `hidden_fields`, campi sensibili e privilegi ridotti.
- `GET /api/v1/users/permissions` espone permessi e `hidden_fields`.
- Frontend `GenericCrudPage` / `FRONTEND_GUIDE` filtra colonne e form, ma **non sostituisce** controlli server-side.
- Audit consumer richiede `tenant_id`; eventi tenantless: `AUDIT_TENANTLESS_EVENTS=skip|reject`, no tenant inventato.

## Global Search & Command Palette

- `GET /api/v1/global/search?q=<term>`: ricerca cross-entity `{ type, id, label, url }`
- `GET /api/v1/users/permissions`
- Frontend `frontend/src/components/core/CommandPalette.jsx`, `useCommandPalette`
- Palette `Ctrl+K` / `Cmd+K`; ricerca debounce 300 ms; `Ctrl+S`, `Esc`; mobile card `<992px`

## Eventi Sales

Conferma `sales_order` emette `sales_order.confirmed` + `order.confirmed`. Consumer `InventoryListener`, `InvoicingListener` sono collegati; il loro stato applicativo dipende da ciò che registrano nei rispettivi moduli. Altri eventi sales/products/purchases/tax e contratti `@1` sono in `contracts/events/`.

---

*Cronologia: Git e [CHANGELOG](../CHANGELOG.md); storico documentale in [ARCHIVE](ARCHIVE).*
