# Changelog

All notable changes to the ERPSEED project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0]

### Added
- Registro storico della documentazione unificato da `DOC_LOG.md` in questo changelog.
- **Global Command Palette**: Modal di comando globale attivabile con `Ctrl+K` / `Cmd+K` per navigazione immediata su tutte le 50+ pagine della piattaforma.
- **Global Keyboard Shortcuts**: Scorciatoie produttive `Ctrl+S` / `Cmd+S` (salvataggio) ed `Esc` (chiusura dialoghi).
- **Responsive Mobile Card View**: Conversione automatica delle tabelle in griglie di `<Card>` espandibili su mobile.
- **Document Line Editing Components**: `InlineEditableTable.jsx` per editing righe ordine e `ProductLookupInput.jsx` per ricerca articoli.
- **Enhanced Sales & Purchases Domain Models**: Campi enterprise per ordini di vendita ed acquisto.
- Responsive viewport hook and unit test suite.
- Mobile desktop-optimization alert banners for visual builders.
- Centralized UX/UI Design Token layer providing theme tokens.
- Unit tests for theme tokens and context.
- Standardized `@ant-design/charts` primary charting library guidance.
- GitHub Actions CI/CD pipeline workflow covering backend Pytest, frontend Vitest, and Lychee markdown link checking.
- `@playwright/test` dependency and `"test:e2e"` script in `frontend/package.json`.
- Capabilities API discovery endpoint and Purchase Returns endpoints documentation.
- Comprehensive business user operational guides for all 24 ERP modules.
- Column customization code examples.
- **Manifest per tutti i moduli:** 39 moduli dichiarano `manifest.yaml` con dipendenze concettuali, porte/eventi e migrazioni.
- **Grafo moduli Mermaid:** comando `erpseed modules graph --format mermaid` per documentare il grafo delle dipendenze.
- **Quality gate (Fase 7.6):** `pyproject.toml` con `ruff`, `mypy --strict`, `vulture`; job CI dedicato.
- **Characterization test dei domini** `sales`, `purchases`, `products`, `invoicing`, `tax`.
- **Piano "Preparazione community (AI Lounge)"** in `docs/ROADMAP.md`: matrice C1–C7, sequenza operativa in 5 passi e criteri di accettazione.

### Changed
- **Fase 7.6 (igiene, nuovo incremento):** riduzione duplicazione jscpd a **2.91 %** (soglia 3 %). Consolidati helper, rimossi 21 path legacy/duplicati. Righe Python backend **54.378** (−4,4 %). Suite completa **298 passed**. `ruff`/`mypy` full-repo, riduzione LOC −15 % e `vulture` restano aperti.
- **Fase 7.1 completata sul caricamento:** i **54 blueprint** di **38 moduli** dichiarati in `manifest.yaml`. `enable`/`disable` rimuove/aggiunge davvero le route. Regime: **363 route**, **132 tabelle**, **291 passed** + **7 passed** (`backend.shared.events`).

## [Unreleased]

### Added
- (Rimossi e spostati nella sezione [1.0.0] sopra)
- **Global Command Palette**: Modal di comando globale (`frontend/src/components/core/CommandPalette.jsx` e `useCommandPalette.js`) attivabile con `Ctrl+K` / `Cmd+K` per navigazione immediata e azioni rapide su tutte le 50+ pagine della piattaforma.
- **Global Keyboard Shortcuts**: Scorciatoie produttive `Ctrl+S` / `Cmd+S` (salvataggio form/modal attivo) ed `Esc` (chiusura dialoghi e drawer).
- **Responsive Mobile Card View**: Conversione automatica delle tabelle in `<GenericCrudPage />` in griglie di `<Card>` espandibili quando `useResponsive().isMobile` è attivo (`<992px`).
- **Document Line Editing Components**: `InlineEditableTable.jsx` per l'editing delle righe ordine in tempo reale e `ProductLookupInput.jsx` per la ricerca articoli debounced con autocompletamento.
- **Enhanced Sales & Purchases Domain Models**: Estensione modelli e schemi di dominio per ordini di vendita ed acquisto con campi enterprise (`currency_id`, `pricelist_id`, `payment_term_id`, `billing_address_id`, `shipping_address_id`, `salesperson_id`, `buyer_id`, `customer_reference`, `supplier_reference`, `warehouse_id`, `landing_costs`, `tax_id` di riga, `discount_percent`, `uom_id`, `expected_delivery_date`).
- Responsive viewport hook (`frontend/src/hooks/useResponsive.js`) and unit test suite (`frontend/src/__tests__/useResponsive.test.js`).
- Mobile desktop-optimization alert banners for visual builders (`WorkflowBuilder.jsx`, `DashboardBuilder.jsx`, `RelationshipManagerPage.jsx`).
- Centralized UX/UI Design Token layer (`frontend/src/theme/tokens.js`) providing theme tokens for colors, spacing, radii, and typography.
- Unit tests for theme tokens and context (`frontend/src/__tests__/tokens.test.js`).
- Standardized `@ant-design/charts` primary charting library guidance in `docs/FRONTEND_GUIDE.md`.
- GitHub Actions CI/CD pipeline workflow (`.github/workflows/ci.yml`) covering backend Pytest, frontend Vitest, and Lychee markdown link checking.
- `@playwright/test` dependency and `"test:e2e"` script in `frontend/package.json`.
- Capabilities API discovery endpoint documentation (`/api/v1/ai/capabilities`) and Purchase Returns endpoints (`/api/v1/purchase-returns`) in `docs/API.md`.
- Comprehensive business user operational guides for all 24 ERP modules in `docs/USER_MANUAL.md`.
- Column customization code examples (`useColumnManagerWithDrawer` and `ColumnSettingsButton`) in `docs/FRONTEND_GUIDE.md`.
- **Manifest per tutti i moduli:** i 39 moduli sotto `backend/modules/` dichiarano ora `manifest.yaml` con dipendenze concettuali, porte/eventi e migrazioni; `ModuleRegistry.scan` li valida senza cicli. Test di copertura manifest aggiunto.
- **Grafo moduli Mermaid:** `erpseed modules graph --format mermaid` (oltre a `text`) per documentare e verificare il grafo delle dipendenze.
- **Quality gate (Fase 7.6):** `pyproject.toml` con `ruff` (complessità ≤ 10), `mypy --strict` su kernel/domain e `vulture`; `.importlinter` con contratti per kernel, dominio puro, compilatore schema e moduli foglia; job CI dedicato a `ruff`, `mypy`, `vulture` e `lint-imports`.
- **Characterization test dei domini** `sales`, `purchases`, `products`, `invoicing`, `tax` in `backend/tests/test_domain_models.py`.
- **Piano "Preparazione community (AI Lounge)"** in `docs/ROADMAP.md`: indicazioni dalla revisione esterna, matrice C1–C7, sequenza operativa in 5 passi e criteri di accettazione. Stato beta dichiarato esplicitamente; nessuna funzionalità non verificata presentata come completata.

### Changed
- **Fase 7.6 (igiene, nuovo incremento):** duplicazione `jscpd` full-repo scesa a **2.91 %** (201 clone, 1.613 righe duplicate su 55.521), sotto la soglia del 3 %. Consolidati helper in `workflow_service`, `custom_modules`, `builder/sys_api`, `orm/environment`, `entities/indirizzo_geografico`, `ai/service`, `ai/tool_executors`, `module_api` e `core/scaffold/commands`; fixture e factory condivise nei test (`backend/tests/helpers.py`). Rimossi 21 path legacy/duplicati (`webhooks.py`, `container.py`, `decorators.py`, `cli/create_admin.py`, `plugin_system/`, service duplicati e seed legacy), aggiornando `cli/reset_db.py`. Righe Python backend **54.378** (circa **−4,4 %** da 56.899). Route e tabelle invariate: **363 route**, **132 tabelle**; suite completa **298 passed**. `ruff`/`mypy` full-repo, riduzione LOC −15 % e `vulture` per modulo restano aperti.
- **Fase 7.1 completata sul caricamento:** i **54 blueprint** di **38 moduli** sono ora dichiarati in `manifest.yaml` (`api.blueprints`) e registrati dal solo `CompositionRoot` in ordine topologico; rimossi tutti i blueprint di modulo da `backend/__init__.py`. `enable`/`disable` rimuove/aggiunge davvero le route e non carica listener o `plugin.py` dei moduli disabilitati. Il registro valida import path, attributi, nomi, prefissi e proprietà del package. Route e tabelle invariate: **363 route**, **132 tabelle**, **291 passed** + **7 passed** (`backend.shared.events`).
- **Fase 7.1 avanzata:** kernel e composition root collegati a un registro che conosce tutti i 39 moduli; CLI `modules` con formato Mermaid. Tutti i 39 manifest validi; **grafo reale `backend.modules` aciclico**; test verifica import cross-modulo dichiarati in `requires` / `optional`. Cicli rotti: `entities ↔ sales`, `entities ↔ purchases`, `projects ↔ users`, con adapter sales/purchases in `backend.app`, `SupplierReadPort`, `SoggettoCustomerReader`, `SoggettoSupplierReader`, `project_members` resta di proprietà di `projects`. Restano caricamento da `ModuleRegistry`, blueprint legacy diretti e `enable/disable` selettivo.
- **Fase 7.6 snellimento:** `backend.schemas` re-export `backend.core.schemas.schemas`; `backend.services.dynamic_api_service`, `generic_service`, `file_processing_service`, `project_service` re-export canonici; `backend.shared.orm.fields` re-export `backend.orm.fields`. Nessun cambio DB; **~2.2k righe duplicate rimosse** dai file; soglia `jscpd` full-repo non ancora raggiunta.
- **Fase 7.2 avanzata:** rimossi i modelli legacy `Modulo` / `ModuloAttivato` (`backend/core/models/modulo.py`, tabelle `moduli` / `moduli_attivati`); `seed_initial` crea e abilita il modulo core `core` tramite `ModuleDefinition` + `TenantModule`. Il concetto `Module` low-code resta separato; la fusione totale `Module` + `ModuleDefinition` + `TenantModule` resta aperta.
- **Roadmap sintetica:** `docs/ROADMAP.md` condensata, stato Fase 7 allineato, verifica automatica **1 solo `EventBus` + 1 solo compilatore schema**, pending conservati; `README.md` aggiornato con stato, comandi quality gate e link.
- **Fase 7.6 (quality gate, nuovo incremento):** `ruff`, `mypy --strict` e `vulture` verdi su `kernel`/`schema`/`domain`, complessità ≤ 10, 4 contratti import-linter verdi, baseline confini **0**; copertura domain **98 %**. `jscpd` full-repo, `ruff`/`mypy` full-repo e riduzione LOC restano aperti. Verifica **293 passed** (`backend.tests` + `backend.shared.events`).
- **Fase 7.6 parziale:** `ruff --fix` scoped su `kernel`/`schema`, `mypy --strict` su `backend.kernel` verde; `vulture`, `jscpd` scoped eseguiti; `jscpd` scoped **1.98 %**; `ruff`/`mypy` full repo + checklist globali non ancora chiusi. Fix root `requirements.txt`: `-r backend/requirements.txt`. Verifica **271 passed**, boundary **0**, frontend **37 passed**, build verde.
- **Fase 7.5 completata:** client TypeScript generato da OpenAPI `frontend/src/api/generated/openapi.ts`, `client.ts`, `npm run generate:api`, `openapi-typescript`, `openapi-fetch`; `backend/openapi.json` aggiunta `POST /api/v1/documents/preview-totals`. Totali canonici backend `calculate_document_totals`, `Decimal`, rounding `ROUND_HALF_UP`, gross/discount/imponibile/IVA/totale per riga e documento, `tax_id`, `tax_rate`, policy per-line document sum; `useDocumentTotals`; `InlineEditableTable` non calcola più `total_price`, `subtotal`, discount, IVA, grand total; rendering `subtotal`, `discount`, `taxable`, `vat`, `total`. `cashrec` estratto in `frontend/packages/cashrec`, `@erpseed/cashrec`, `frontend/src/lib/cashrec` shim; `CashRecTool`. `GenericCrudPage` `schemaDriven` + `schemaFields`, `backend.schema.render_ui`. Frontend **37 passed**, build verde; backend **271 passed**, boundary **0**.
- **Fase 7.4 completata:** nuovo `backend/schema`, compilatore canonico puro `SchemaSpec → CompiledArtifacts`, `compile_schema`, `apply_schema`, `apply_runtime`, mode build-time/runtime; `CodeGenerator` spostato in `backend/schema/code_generator.py`; `core.scaffold` shim; Builder adapter; `generate_schema_diff_sql`; scaffold + `scaffold_from_yaml` + Builder convergono. Output modello/API/scaffolding, migration SQL, JSON Schema, TypeScript, UI; `erpseed schema apply`, `python -m backend.cli schema`, root `erpseed`, `erpseed.cmd`; custom per-tenant JSONB + GIN `custom_fields`, `tenant_id`, typed extension. Test `test_schema_compiler`. Full suite 263 passed; boundary 0. ADR [0003](docs/adr/0003-schema-fonte-unica.md).
- **Documentazione ottimizzata:** `README` root snellito e corretto; `docs/INDEX.md` come entry point con percorsi e accessi; `ARCHITECTURE`, `GETTING_STARTED`, `DEVELOPER_GUIDE`, `FRONTEND_GUIDE`, `USER_MANUAL`, `AGENTMESH`, `IMPLEMENTATION_PLAN`, `SCAFFOLD_ENGINE_PROPOSAL`, `ROADMAP`, `TECHNICAL_SPEC_ENTERPRISE` condensati e allineati; rimosse referenze obsolete `backend/models`, `backend/plugins`, Redis event bus, `flask db`, versioni sbagliate; contratti eventi + ADR + archivio + audit collegati; `git diff --check`, link interni, test e boundary verificati.
- Fase 7.3 completata; verifica finale suite `backend/tests` + `backend/shared/events`: **254 passed**, boundary **0**, `openapi.json` ripristinato. Eventi runtime scritti sul bus emessi solo da producer/trigger, relay outbox; scaffold CQRS aggiornato.
- Fase 7.3 (nono blocco, policy audit tenant): eventi senza `tenant_id` non creano righe con tenant inventato; `AUDIT_TENANTLESS_EVENTS=skip` (default, warning + skip) o `reject` (fallimento senza marker `processed_event`); `audit_logs.tenant_id` resta non-null/FK. Test aggiuntivi.
- Fase 7.3 (ottavo blocco, contratti eventi): `contracts/events/<event_type>@1.json`, schema payload + envelope SPEC-05, eventi versionati; breaking change `@2`; test `test_event_contracts`.
- Fase 7.3 (settimo blocco, products/purchases): products/purchases scrivono stato + evento nella stessa transazione, `commit`, `_finish`, single commit, relay, rollback. Products `Create/Update/Delete/UpdateStock`; purchases `Create/Update/Delete/Confirm/Receive/Cancel`; `PurchaseOrderDeletedEvent`.
- Fase 7.3 (sesto blocco, porte sincrone): `CustomerReadPort` Protocol + `SoggettoCustomerReader`, injection + composition; rimossa query `Soggetto` dall'handler sales.
- Fase 7.3 (quinto blocco, relay schedulato): `flask outbox-relay`; `relay_once`, `relay_periodically`; `--limit`, `--interval`, `--max-runs`; schedulazione esterna cron/systemd o loop.
- Fase 7.3 (quarto blocco, consumer esistenti): `read_model`, `sales_inventory`, `sales_invoicing` avvolti in `run_once`; read model re-raise.
- Fase 7.3 (terzo blocco, consumer unificati + `processed_event`): webhook, workflow, audit e invalidazione cache sono consumer del bus canonico. `trigger_webhook`, `backend.webhook_triggers`, `backend.core.services.webhook_service.trigger_webhook`, `WebhookService.trigger_event`, `WorkflowService.trigger_event` non aprono più trigger paralleli; `trigger_webhook` pubblica un solo evento. `EventBus` supporta handler wildcard `"*"`. Consumer built-in (`webhook`, `workflow`, `audit`, `cache`) registrati su `"*"`, wrappati in `run_once`. Tabella `processed_event(event_id, consumer, processed_at, event_type, tenant_id)` con unicità `(event_id, consumer)`. Bug `DomainEvent.metadata`. Test: `backend/tests/test_event_consumers.py`. Suite completa: 223 passed; boundary 0.
- Fase 7.3 (secondo blocco, outbox transazionale): aggiunto modulo `backend/modules/outbox` con tabella `outbox_event`. `OutboxService.record` scrive l'evento nella stessa transazione dello stato (senza commit); `OutboxService.publish_pending` relay eventi non pubblicati sul bus canonico e li marca (`at-least-once`). `SalesOrderRepository` espone `commit`. Sales `Create`/`Update`/`Delete`/`Confirm`/`Cancel` scrivono stato + evento, unico commit, relay, rollback su errore. Aggiunto `entity_id`. Sales dichiara `outbox@^1.0.0`. `create_app` importa `Carrier`/`Incoterm`. Test: `backend/tests/test_outbox.py`. Suite completa: 212 passed; boundary 0.
- Fase 7.3 (primo blocco, eventi): unificati i tre `EventBus` su `backend/kernel/event_bus.py` con envelope `DomainEvent` versionato (id, version, tenant, occurred_at, correlation/causation, actor). `shared.events` e `core.event_bus` sono ora shim; `create_app`, `CompositionRoot` e i service API di `products`/`sales`/`purchases` condividono il singleton `get_event_bus()`, quindi i listener globali ricevono finalmente gli eventi dei command handler. Aggiunto l'ADR `docs/adr/0004-domain-events-single-bus.md`. Test: 20 passed sui bus; suite completa da rieseguire.
- Fase 7.2 (abolizione `backend/plugins/`): eliminata la directory dei plugin. HR è un modulo standard (`backend/modules/hr/` con modelli in `infrastructure/models.py` e API in `api.py`), le route di magazzino sono in `backend/modules/inventory/routes.py` accanto alle movement-reasons, e le route contabili in `backend/modules/accounting/api.py`. `BasePlugin`/`PluginRegistry`/`create_plugin_manager` vivono in `backend/app/plugin_registry.py` e scoprono gli `plugin.py` opzionali sotto `backend/modules/<nome>/`. `backend.plugins` non è più importabile e un test di ownership lo impone. Test suite: 197 passed, boundary 0.
- Fase 7.2 (rimozione package legacy): eliminati `backend/models/` e il monolite `backend/models.py`; i ~120 import residui in `core`, `cli`, `services`, `seeds`, `orm`, `shared`, `plugins` e `tests` ora puntano ai moduli proprietari. `backend.models` non è più importabile e un test di ownership lo impone.
- Fase 7.2 (completamento hotspot): tutti i modelli residui sono di proprietà dei rispettivi moduli — `User`/`UserRole` → `users`, `Project` → `projects`, `AIConversation` → `ai`, `ChartLibraryConfig` → `analytics`, `Contract` → `contracts`, `Lead`/`Opportunity` → `crm`, `Incoterm`/`Carrier` → `logistics`, `PriceList*` → `pricing`, `BusinessProject`/`Timesheet*` → `project_management`, `PurchaseRequest*`/`RFQ*`/`SupplierQuotation*` → `purchase_requests`, `PurchaseReturn*` → `purchase_returns`, `Report*` → `report_designer`, `RiBa*` → `riba`, `TaxRate` → `tax`, `UnitOfMeasure` → `uom`, `Vat*`/`IntrastatDeclaration` → `vat`, `MovementReason` → `inventory`, `Sys*` → `builder`, `Workflow*`/`Webhook*` → `automation`. `backend/models/*.py` restano shim di compatibilità, `backend/models/__init__.py` e i consumatori importano dai moduli proprietari; la baseline dei confini import scende da 89 a **0** violazioni. `backend/modules/builder/__init__.py` è reso leggero (blueprint legacy in `sys_api.py`) e `backend/modules/ai/__init__.py` usa export lazy per evitare cicli di import.
- Fase 7.2: i modelli `Lot`/`SerialNumber`, i modelli manufacturing (`BillOfMaterial`, `BOMLine`, `WorkCycle`, `WorkPhase`, `ProductionOrder`, `ProductionOrderMaterial`) e `MRPRun`/`MRPSuggestion` sono di proprietà dei moduli `lot`, `manufacturing` e `mrp`; aggiunti i manifest, i percorsi `backend/models/` restano re-export temporanei e la baseline dei confini import scende da 92 a 89 violazioni.
- Fase 7.2: creato il modulo standard `accounting` proprietario dei modelli contabili; `backend/plugins/accounting/models.py` resta un re-export temporaneo e `invoicing`, `maturities` e `fattura_elettronica` importano dal modulo. Aggiunti i manifest di `accounting` e `invoicing`; la baseline dei confini import scende da 97 a 94 violazioni.
- Fase 7.2: i modelli `Maturity` e `GoodsReceipt`/`GoodsReceiptLine` sono di proprietà dei moduli `maturities` e `goods_receipt`; i percorsi `backend/models/` restano re-export temporanei, aggiunti i manifest dei due moduli e la baseline dei confini import scende da 94 a 92 violazioni.
- Fase 7.2: i modelli `SalesOrder`/`SalesOrderLine` e `PurchaseOrder`/`PurchaseOrderLine` sono di proprietà dei moduli `sales` e `purchases`, che espongono un proprio `manifest.yaml`; i percorsi `backend/models/` restano re-export temporanei e la baseline dei confini import scende da 114 a 97 violazioni.
- Avviata la Fase 7.1: aggiunti kernel framework-free, Result/Money/clock/ID, command/event bus, registro manifesti con controllo dipendenze/cicli e CLI `modules`.
- Avviata la Fase 7.0 della Roadmap Enterprise: bootstrap amministratore senza credenziali predefinite, scansione segreti Gitleaks, audit baseline e fitness check dei confini import.
- **Completamento Roadmap Q3-Q4 2026**: Raggiungimento del 100% degli obiettivi previsti in `docs/ROADMAP.md` (UX/UI Excellence, Command Palette, Shortcuts, Mobile Card View, Data Models, i18n).
- Configured responsive breakpoint (`lg`) and auto-collapse (`collapsedWidth="0"`) on `ProjectLayout.jsx` Sider for mobile/tablet navigation (<992px).
- Fixed template listing sorting in `TemplateService` to ensure deterministic ordering across all file systems.
- Refactored `Dashboard.jsx`, `Products.jsx`, `Sales.jsx`, `PurchaseOrders.jsx`, and `SoggettiPage.jsx` to replace Bootstrap utility classes with native Ant Design layout components (`Flex`, `Space`, `Card`, `List`).
- Removed unused empty file `frontend/src/pages/Sidebar.jsx`.
- Reconciled status of all 24 ERP blocks across `docs/IMPLEMENTATION_PLAN.md` to reflect completed implementations.
- Updated multi-tenancy documentation in `docs/ARCHITECTURE.md` to accurately represent Row-Level Isolation (`tenant_id` + `TenantFilter`) and documented `tenant_filter.py` as primary while `query_filter.py` is deprecated.
- Updated `docs/DEVELOPER_GUIDE.md` tutorial for creating new modules to enforce the CQRS pattern.
- Converted core architecture and dependency diagrams in `docs/ARCHITECTURE.md` and `docs/IMPLEMENTATION_PLAN.md` to GitHub-native Mermaid syntax.
- Standardized documentation metadata footers across `docs/`.

### Security
- Rimossi i valori letterali di `OIDC_CLIENT_SECRET` da `README.md` e `docs/GETTING_STARTED.md`: ora si legge dal proprio `.env`.
- `.env.secret` (con password PostgreSQL reale) rimosso dal tracking e ignorato; `.gitignore` ora esclude `.env.*` tranne `.env.example`.
- `db.sqlite3` (0 byte) rimosso dal tracking e ignorato: nessun artifact DB pubblicato.
- **Azioni ancora obbligatorie prima di invitare contributor:** ruotare client secret Keycloak e password PostgreSQL e ripulire la history Git (tracciate come Fase 8.7 nella roadmap).

### Fixed
- `SalesInvoice.calculate_totals` non somma più due volte l'IVA: `subtotal` è al netto dell'imposta, `tax_amount` calcolato per riga, `total = subtotal + tax_amount`.
- `SalesInvoice.from_dict` converte `date`/`due_date` ISO in oggetti `date`, evitando `AttributeError` in `to_dict`.
- Rimossi import inutilizzati e modernizzati tipi/import nei domini `sales`, `purchases`, `products`, `invoicing`, `tax`; `Result` usa la sintassi generica PEP 695.

### Documentation history

Le voci seguenti sono consolidate dal precedente `DOC_LOG.md`.

#### 2026-09-10 — Roadmap Q3-Q4 2026 e overhaul documentazione
- Aggiornamento README, indice e guide sviluppo per Command Palette, scorciatoie, vista mobile, modelli CQRS, i18n e stato roadmap.
- Verifica di coerenza documentale; i "100% completato" storici restano dichiarazioni da confermare con l'audit Enterprise.

#### 2026-06-11 — Deprecazione Bootstrap e consolidamento
- Deprecati gli utility Bootstrap residui nelle pagine target e builder.
- Consolidati changelog, roadmap, implementation plan e indici documentali.

#### 2026-06-11 — Consolidamento documentazione
- Spostato codice logistics fuori da `docs/`.
- Creato il setup unico `docs/GETTING_STARTED.md`.
- Uniti i tutorial Fleet e i documenti AgentMesh.
- Aggiornati indice e riferimenti root.

#### 2026-06-09 — Refactoring documentazione
- Creato l'indice master e unificati i duplicati di analisi.
- Aggiornate le guide README e backend.

## [1.0.0] - 2026-06-11

### Added
- Completed all 24 vertical ERP blocks (Accounting, Invoicing, Purchases & Returns, Sales & CRM, Inventory, Manufacturing, HR Payroll & Training, Project Management, Analytics).
- Electronic invoicing XML generation (`FatturaElettronicaPA 1.2`).
- AgentMesh adapter gateway and capabilities registry for agentic ERP integration.
- Redis caching layer on high-traffic GET endpoints (Maturities, VAT, Inventory).
- Table column customization (`Personalizza Colonne`) across 44 UI pages.
