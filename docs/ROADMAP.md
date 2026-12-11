# ERPSeed — Roadmap verso l'Eccellenza Enterprise (2027–2028)

> **Visione:** diventare il **riferimento open-source** per piattaforme ERP modulari: nucleo piccolo e verificabile, moduli indipendenti, contabilità inattaccabile, sicurezza by design, localizzazione come pacchetto.
>
> **Principi:** KISS/Unix (una cosa per componente, interfacce testuali componibili) · DRY (una sola fonte per ogni verità) · Disaccoppiamento verificato da CI.
>
> **Specifica tecnica di riferimento:** [`TECHNICAL_SPEC_ENTERPRISE.md`](TECHNICAL_SPEC_ENTERPRISE.md) (le sigle `SPEC-xx` e `F-xx` rimandano a quel documento).
> **Stato funzionale dei blocchi ERP:** [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md) · **Storico Fasi 0-5:** [`ARCHIVE/COMPLETED_PHASES.md`](ARCHIVE/COMPLETED_PHASES.md) · **Roadmap Q3-Q4 2026 e Fase 6:** [`ARCHIVE/ROADMAP_Q3-Q4_2026.md`](ARCHIVE/ROADMAP_Q3-Q4_2026.md)

---

## 1. Dove siamo (base di partenza)

Le fondamenta funzionali sono state costruite: builder low-code, multi-tenancy, CQRS per modulo, workflow, AI, contabilità e localizzazione italiana, HR, magazzino, produzione, CRM, UX avanzata (Command Palette, vista mobile, editing inline) e Scaffold Engine (Fasi 0–6, dichiarate completate).

**Cambio di strategia.** Fino ad oggi la crescita è avvenuta per *aggiunta di funzioni*. Per diventare un riferimento enterprise la crescita passa a *consolidamento, verificabilità e fiducia*:

| Da | A |
| --- | --- |
| Molti meccanismi (modules / plugins / marketplace; dynamic_api / builder / scaffold) | **Un meccanismo per responsabilità** |
| Confini per convenzione | **Confini imposti in CI** |
| Isolamento tenant nel middleware | **Isolamento nel database (RLS) + claim JWT** |
| Logica fiscale nel core | **Core neutro + pacchetti `l10n_*`** |
| "100 % completato" | **Metriche misurabili e rilasci semantici** |

> ⚠️ **Nota di coerenza documentale (F-15).** La versione precedente di questa ROADMAP, aggiornata il 10/09/2026, riportava come completati obiettivi di Q4 2026 e la Fase 6 (Q1 2027). Lo stato di tali voci va **riallineato all'effettivo stato dei commit** durante l'audit della Fase 7.0; fino ad allora sono da considerarsi "dichiarate completate, da verificare".

---

## 2. Regola di governo

> **Feature freeze funzionale fino al termine della Fase 7.** Sono ammessi solo bugfix, sicurezza e interventi previsti da questa ROADMAP.
> **Ogni PR deve lasciare la base di codice più piccola o più semplice** (meno righe, meno duplicazioni, meno dipendenze), oppure motivare l'eccezione con un ADR.

---

## 3. Panoramica delle fasi

| Fase | Periodo | Tema | Esito misurabile |
| --- | --- | --- | --- |
| **7.0** | Dic 2026 – Gen 2027 | **Quick win di sicurezza + Audit di baseline** | 0 credenziali predefinite; baseline metriche pubblicata |
| **7** | Q1 – Q2 2027 | **Fondamenta di disaccoppiamento** | 0 violazioni di confine; 1 meccanismo di estensione; 1 bus eventi |
| **8** | Q2 – Q3 2027 | **Sicurezza e multi-tenancy enterprise** | RLS 100 %; test cross-tenant su ogni endpoint; SSO/MFA |
| **9** | Q3 – Q4 2027 | **Nucleo finanziario e localizzazione** | `Money` ovunque; ledger immutabile; `l10n_it` separato |
| **10** | Q4 2027 – Q1 2028 | **Scala, osservabilità, operatività** | SLO misurati; reference deployment K8s; DR testato |
| **11** | Q1 – Q2 2028 | **Piattaforma ed ecosistema** | SDK moduli; moduli firmati; API pubblica v1 stabile |
| **12** | Q2 – Q3 2028 | **Riferimento di settore** | Release LTS; audit sicurezza esterno; benchmark pubblici |

Le date sono indicative e vanno ricalibrate al termine della Fase 7.0 con i dati dell'audit.

---

## 4. Dettaglio delle fasi

### Fase 7.0 — Quick win e Audit di baseline (Dic 2026 – Gen 2027)

| # | Attività | Rif. | Stato |
| --- | --- | --- | --- |
| 7.0.1 | Rimuovere `admin123`/`admin@erpseed.org` da README e seed; comando `erpseed bootstrap` per il primo admin | F-05, SPEC-08 | ✅ |
| 7.0.2 | Scansione segreti (`gitleaks`) e storico commit | SPEC-08 | ✅ |
| 7.0.3 | Eseguire l'**Audit di conferma A1–A11** e pubblicare `docs/audit/AUDIT_BASELINE.md` | §9 spec | ✅ |
| 7.0.4 | Introdurre `import-linter` in **modalità baseline** (le violazioni esistenti non possono crescere) | SPEC-02 | ✅ |
| 7.0.5 | Riallineare ROADMAP/IMPLEMENTATION_PLAN allo stato reale; unire `DOC_LOG.md` in `CHANGELOG.md` | F-15, SPEC-14 | ✅ |
| 7.0.6 | Aggiungere descrizione, topic, `SECURITY.md`, `CONTRIBUTING.md`, template issue/PR | F-16 | ⏳ (file/template aggiunti; descrizione/topic richiedono permesso GitHub) |
| 7.0.7 | PostgreSQL come DB unico in sviluppo e CI (compose + CI) | F-11, SPEC-09 | ✅ |

**Definition of Done:** baseline numerica pubblicata; nessuna credenziale di default; CI blocca nuove violazioni di confine.

---

### Fase 7 — Fondamenta di Disaccoppiamento (Q1 – Q2 2027)

*Obiettivo: struttura semplice, un solo posto per ogni cosa, confini imposti da macchina.*

**7.1 Kernel e composition root** (SPEC-01, SPEC-02)
- Creare `backend/kernel/` (event bus, command bus, `Money`, `Result`, errori, clock, ID) e `backend/app/` come unico punto che conosce tutti i moduli.
- Introdurre `manifest.yaml` e il **registro moduli** con risoluzione delle dipendenze e fallimento all'avvio su cicli o versioni incompatibili.
- CLI: `erpseed modules list|enable|disable|graph`.

**Avanzamento 7.1:** `backend/kernel/` e `backend/app/` sono presenti e usati dalla composition root. Tutti i **39** moduli sotto `backend/modules/` dichiarano `manifest.yaml` (nome, versione, `api_version`, dipendenze `requires`/`optional`, porte/eventi, migrazioni); `ModuleRegistry.scan` valida dipendenze, versioni e cicli e risolve l'ordine. `erpseed modules list|enable|disable|graph` è operativo; `graph` supporta `--format text|mermaid`. Il test `test_every_module_directory_declares_a_manifest` impedisce l'aggiunta di moduli senza manifesto. Le dipendenze dichiarate sono concettuali e prive di cicli: gli import reali tra moduli restano da rifattorizzare secondo SPEC-01.

**7.2 Consolidamento strutturale** (SPEC-03)
- Eliminare `backend/models/`: ogni modello nel modulo proprietario.
- **Abolire `backend/plugins/`**: Accounting, HR, Inventory diventano moduli standard.
- Fondere `Module`/`Modulo` in un solo concetto; un solo `inventory`.
- Layout uniforme dei moduli (`domain/ application/ adapters/ migrations/ tests/`).
- Ordine di migrazione: foglie del grafo → centro (`products`, `entities` → `inventory` → `sales`/`purchases` → `invoicing`).

**Avanzamento 7.2:** ogni modello SQLAlchemy applicativo appartiene al modulo proprietario sotto `<modulo>/infrastructure/models.py`. `backend/models/`, `backend/models.py`, `backend/plugins/` sono stati rimossi; i consumer interni puntano ai moduli proprietari. `inventory` è un modulo unico; il consolidamento **Module + inventory** e il layout uniforme sono in lavorazione; tutti i moduli hanno ora un `manifest.yaml` (vedi 7.1). Consolidamento `Module`/`Modulo` resta aperto. Lifecycle opzionale in `backend/app/plugin_registry.py`, discovery `backend/modules/<nome>/plugin.py`. Verifica `backend.models` / `backend.plugins` imports **0**; directory `backend/models/`, `backend/models.py`, `backend/plugins/` rimosse. Stampa reale + comandi CLI in [ARCHITECTURE](ARCHITECTURE.md) e [CHANGELOG](../CHANGELOG.md).

**7.3 Comunicazione tra moduli** (SPEC-05)
- [x] Porte (`Protocol`) per le letture sincrone; **eventi di dominio + outbox transazionale** per le scritture.
- [x] Webhook, Workflow, Audit e invalidazione cache diventano *consumer* dello stesso bus; rimozione dei bus paralleli.
- [x] Catalogo eventi versionati in `contracts/events/` + test di contratto.

**7.3 condensata.** Fase completata e verificata.

- **Bus unico:** `backend/kernel/event_bus.py` `DomainEvent` + `EventBus`; shim `shared.events` / `core.event_bus`; singleton `get_event_bus()`; consumer singoli; `trigger_webhook` pubblica un evento; niente re-publish/trigger paralleli; `create_app`, `CompositionRoot`, Sales/Products/Purchases/Tax puntano al bus comune.
- **Envelope:** `event_id`, `event_type`, `version`, `tenant_id`, `occurred_at`, `correlation_id`, `causation_id`, `actor`, `payload`. Contratti `contracts/events/<event_type>@1.json`; breaking change `@2`; `test_event_contracts`.
- **Outbox:** `outbox_event` + `OutboxEvent`; `OutboxService.record` + `commit`, `publish_pending`, rollback; scritture atomici; evento e stato stessa transazione; aggregato `sales_order`, `product`, `purchase_order`, `tax_rate`.
- **Migrazioni:** Sales `Create/Update/Delete/Confirm/Cancel`, Products `Create/Update/Delete/UpdateStock`, Purchases `Create/Update/Delete/Confirm/Receive/Cancel`, Tax `Create/Update/Delete`; `PurchaseOrderDeletedEvent`, `ProductLowStockEvent`, `ProductStockChangedEvent`, `ProductCreatedEvent`, `ProductUpdatedEvent`, `ProductDeletedEvent`, `PurchaseOrder*`, `SalesOrder*`; scaffold CQRS.
- **Idempotenza:** `processed_event(event_id, consumer, processed_at, event_type, tenant_id)`; `run_once`; consumer `read_model`, `sales_inventory`, `sales_invoicing`, `webhook`, `workflow`, `audit`, `cache`.
- **Consumer:** webhook, workflow, audit, cache invalidation, read model, sales; wildcard `*`; workflow + webhook ricevono payload.
- **Relay:** `flask outbox-relay`, `relay_once`, `relay_periodically`, `--limit`, `--interval`, `--max-runs`; cron/systemd; relay invocato dopo commit; at-least-once.
- **Porte:** `CustomerReadPort` `Protocol`, `SoggettoCustomerReader`, injection + composition; rimossa query `Soggetto` diretta. Porte aggiuntive in Fase 7.4 non bloccano la 7.3.
- **Audit tenant:** eventi senza tenant no audit con tenant inventato; `AUDIT_TENANTLESS_EVENTS=skip|reject`; `audit_logs.tenant_id` non-null FK.
- **Decisione:** [ADR 0004](adr/0004-domain-events-single-bus.md); verifica **254 passed**, boundary **0**, `openapi.json` ripristinato. I conteggi storici per blocco sono in `CHANGELOG`; non duplicati qui.

**7.4 Fonte unica dello schema** (SPEC-04)
- [x] Unificare `scaffold`, `builder` e `dynamic_api` in `backend/schema/`: compilatore puro `schema → artefatti`, modalità **build-time / runtime**; `CodeGenerator` canonico, `backend.core.scaffold.generator` shim, `Builder.CodeGenerator` adapter, `generate_schema_diff_sql` re-export/collegamento Dynamic API.
- [x] `erpseed schema apply` + `python -m backend.cli schema apply` + `python erpseed schema apply`; `apply_schema`; output modello, migration, JSON Schema, client TypeScript, UI, backend/frontend scaffolding, runtime registration. CLI root `erpseed`, `erpseed.cmd`.
- [x] Campi custom per-tenant: `custom_per_tenant`, JSONB `custom_fields`, GIN `jsonb_path_ops`, `tenant_id`, documentazione per typed extension tables.
- [x] Contratti + test `backend/tests/test_schema_compiler.py`. Verifica **263 passed**, boundary **0**. ADR [0003](adr/0003-schema-fonte-unica.md).
- Compatibilità `scaffold_from_yaml`, `scaffold_module`, `POST /api/v1/builder/scaffold`, `BuilderService`, Dynamic API restano adapter; nessun secondo compilatore.

**7.5 Frontend senza logica di dominio** (SPEC-10)
- [x] Client TypeScript generato da OpenAPI: `frontend/src/api/generated/openapi.ts`, `client.ts`, `npm run generate:api`, `openapi-typescript`, `openapi-fetch`, `backend/openapi.json`.
- [x] Totali documento calcolati dal backend: `POST /api/v1/documents/preview-totals`, `calculate_document_totals`, `Decimal`, discount + imponibile + IVA + totale per riga/documento, rounding `ROUND_HALF_UP`, `tax_id`, `tax_rate`, no calcoli `InlineEditableTable`; hook `useDocumentTotals`, rendering `subtotal`, `discount`, `taxable`, `vat`, `total`.
- [x] `cashrec` estratto in pacchetto autonomo `frontend/packages/cashrec`, `@erpseed/cashrec`, engine/parser/report/history/worker, `xlsx`, `exceljs`; `frontend/src/lib/cashrec` shim; app usa package; `CashRecTool`; test + build.
- [x] `GenericCrudPage` `schemaDriven`, `schemaFields`, columns/formFields, rendering schema-driven emesso da `backend.schema.render_ui`.
- [x] Verifica backend **271 passed** + document totals; frontend **37 passed**; build verde; boundary **0**.

**7.6 Igiene del codice (KISS/DRY)** (SPEC-02, SPEC-13)
- `ruff` + `mypy --strict` su `kernel`/`domain`, `vulture` (codice morto), `jscpd` (duplicazioni), complessità ≤ 10.
- *Characterization test* prima di ogni modulo toccato.

**Avanzamento 7.6 (parziale):** configurazione unica in `pyproject.toml` (`ruff` con complessità mccabe ≤ 10, `mypy --strict` su `backend/kernel` e `backend/modules/*/domain`, `vulture`); nuovi contratti import-linter per kernel, purezza del dominio e del compilatore di schema, indipendenza dei moduli foglia. La CI esegue `ruff`, `mypy`, `vulture`, `lint-imports` e il controllo della baseline dei confini. Sul perimetro `kernel`/`domain` i gate sono verdi; `jscpd` full-repo, `ruff`/`mypy` full-repo e la riduzione LOC restano aperti. Aggiunti *characterization test* per i domini `sales`, `purchases`, `products`, `invoicing`, `tax` (copertura domain **98 %**), che hanno anche corretto due difetti reali: il doppio conteggio IVA in `SalesInvoice.calculate_totals` e il parsing delle date in `SalesInvoice.from_dict`.

**Definition of Done Fase 7**
- [x] 0 violazioni `import-linter` (baseline azzerata; 4 contratti architetturali attivi)
- [x] `backend/models/` rimosso
- [x] `backend/plugins/` rimosso
- [ ] 1 solo bus eventi, 1 solo compilatore di schema
- [ ] Duplicazione `jscpd` < 3 %; righe backend −15 % a parità di funzioni
- [x] Copertura `domain/` ≥ 90 % sui moduli migrati (98 % sui domini con codice)

---

### Fase 8 — Sicurezza e Multi-tenancy Enterprise (Q2 – Q3 2027)

| # | Attività | Rif. |
| --- | --- | --- |
| 8.1 | **Row-Level Security** PostgreSQL su tutte le tabelle con `tenant_id` (`FORCE ROW LEVEL SECURITY`, ruolo applicativo senza `BYPASSRLS`, `SET LOCAL app.tenant_id`) | SPEC-08 |
| 8.2 | Tenant derivato dal **claim JWT**; header/sottodominio solo se coerenti, altrimenti 403 | F-04 |
| 8.3 | **Suite di isolamento cross-tenant** generata dal registro delle route (100 % endpoint) | SPEC-08 |
| 8.4 | SSO **OIDC/SAML**, MFA (TOTP/WebAuthn), rotazione/revoca refresh token | SPEC-08 |
| 8.5 | **RBAC + ABAC** e sicurezza a livello di campo | SPEC-08 |
| 8.6 | **Audit log append-only con catena di hash**, export verso SIEM | SPEC-08 |
| 8.7 | Supply chain: SBOM CycloneDX, `pip-audit`/`npm audit`, CodeQL/Semgrep, immagini firmate | SPEC-08 |
| 8.8 | GDPR: registro trattamenti, export/anonimizzazione dati personali | SPEC-08 |
| 8.9 | Sostituzione di `eventlet` con runtime supportato (ADR 0009) | F-14 |

**DoD:** RLS su 100 % delle tabelle tenant; 0 accessi cross-tenant nei test; 0 finding critici aperti; `SECURITY.md` operativo.

---

### Fase 9 — Nucleo Finanziario e Localizzazione (Q3 – Q4 2027)

| # | Attività | Rif. |
| --- | --- | --- |
| 9.1 | `Money(amount, currency)` con `Decimal`/`NUMERIC(19,4)`; arrotondamento esplicito; regola CI contro `float` monetari | F-09, SPEC-06 |
| 9.2 | Modulo **`ledger`**: partita doppia immutabile, storni, periodi contabili chiudibili, vincoli DB di quadratura | SPEC-06 |
| 9.3 | **Posting engine** con regole di contabilizzazione dichiarative (YAML), alimentato da eventi di vendite, acquisti, magazzino, payroll | SPEC-06 |
| 9.4 | Test di proprietà (Hypothesis): `Σ dare = Σ avere`; ricostruzione saldi a data arbitraria | SPEC-06 |
| 9.5 | Estrazione di **`l10n_it`**: FatturaPA, registri/liquidazione IVA, Intrastat, Ri.Ba., piano dei conti, termini di pagamento | F-07, SPEC-07 |
| 9.6 | Porte `TaxEnginePort`, `EInvoicePort`, `ChartOfAccountsProvider` nel core | SPEC-07 |
| 9.7 | Verifica delle versioni schema FatturaPA/SdI contro le specifiche ufficiali vigenti; configurazione anziché costanti | SPEC-07 |
| 9.8 | Modello documentale predisposto a **EN 16931 / Peppol**; secondo pacchetto di prova (`l10n_de` o `l10n_fr`) per validare l'astrazione | SPEC-07 |

**DoD:** ERPSeed funziona **senza** `l10n_it` abilitato; golden file fiscali approvati da un consulente; zero `float` monetari.

---

### Fase 10 — Scala, Osservabilità, Operatività (Q4 2027 – Q1 2028)

| # | Attività | Rif. |
| --- | --- | --- |
| 10.1 | Log JSON strutturati; **OpenTelemetry** (tracce + metriche) con `correlation_id` end-to-end API→comando→evento→consumer | SPEC-11 |
| 10.2 | `/health/live`, `/health/ready`, metriche RED per modulo | SPEC-11 |
| 10.3 | **Job asincroni** (PDF, import/export, MRP, riconciliazioni, SdI) con retry, backoff e DLQ | SPEC-11 |
| 10.4 | `Idempotency-Key` sulle creazioni di documento | SPEC-11 |
| 10.5 | Migrazioni per modulo, politica *expand → migrate → contract*, test di upgrade in CI | SPEC-09 |
| 10.6 | Partizionamento tabelle ad alto volume (movimenti, journal, audit, outbox); budget di query e rilevamento N+1 | SPEC-09 |
| 10.7 | **Benchmark riproducibili** (k6/Locust), pubblicati per release; calibrazione degli SLO | §7 spec |
| 10.8 | Immagini minimali non-root, **chart Helm**, reference deployment Kubernetes HA | SPEC-11 |
| 10.9 | Backup/restore **testati**, RPO/RTO dichiarati, runbook incidenti | SPEC-11 |

**DoD:** SLO definiti e misurati in CI/benchmark; ripristino da backup dimostrato; deploy HA documentato e riproducibile.

---

### Fase 11 — Piattaforma ed Ecosistema (Q1 – Q2 2028)

| # | Attività | Rif. |
| --- | --- | --- |
| 11.1 | **API pubblica `/api/v1` stabile**: paginazione a cursore, filtri uniformi, ETag/`If-Match`, deprecazione ≥ 12 mesi con header `Sunset` | SPEC-12 |
| 11.2 | **SDK moduli** (`erpseed module new`): scheletro conforme con manifest, test di contratto e CI | SPEC-12 |
| 11.3 | Pacchetto modulo **firmato** (manifest + SBOM + firma); permessi dichiarati e applicati a runtime | SPEC-12 |
| 11.4 | Marketplace come **canale di distribuzione** dello stesso formato modulo | SPEC-03/12 |
| 11.5 | Connettori come moduli adapter: banche (PSD2/CBI), corrieri, e-commerce, SdI | SPEC-12 |
| 11.6 | **AgentMesh** vincolato alle stesse API/porte, permessi dell'utente delegante, audit completo, approvazione umana per scritture sensibili | SPEC-12 |
| 11.7 | Documentazione generata: OpenAPI, grafo moduli, catalogo eventi | SPEC-14 |

**DoD:** un contributor esterno pubblica un modulo funzionante seguendo solo la documentazione.

---

### Fase 12 — Riferimento di Settore (Q2 – Q3 2028)

| # | Attività | Rif. |
| --- | --- | --- |
| 12.1 | **Release 1.0 LTS** con politica di supporto e SemVer di prodotto e moduli | SPEC-14 |
| 12.2 | **Audit di sicurezza esterno** e penetration test, report pubblicato | SPEC-08 |
| 12.3 | Percorso verso **ISO/IEC 27001** (readiness) e controlli SOC 2 per le distribuzioni gestite | — |
| 12.4 | Benchmark pubblici e *case study* dei flussi O2C/P2P con dati sintetici | SPEC-13 |
| 12.5 | Demo pubblica, sito di documentazione, `GOVERNANCE.md`, programma contributor | SPEC-14 |
| 12.6 | Revisione di accessibilità (WCAG 2.2 AA) e localizzazione UI oltre IT/EN | SPEC-10 |

**DoD:** release 1.0 LTS pubblicata; ≥ 3 moduli di terze parti; report di sicurezza esterno senza finding critici aperti.

---

## 5. Cosa NON faremo (anti-obiettivi KISS)

- Nessun nuovo modulo funzionale (es. nuovi verticali) prima del termine della Fase 7.
- Nessun secondo meccanismo di estensione, di generazione di schema o di notifica eventi.
- Nessun microservizio prematuro: **monolite modulare** come default; l'estrazione di un modulo in servizio è possibile solo grazie a porte ed eventi già puliti, e con ADR.
- Nessuna astrazione prima del **terzo uso** reale (*rule of three*).
- Nessuna logica fiscale o contabile nel frontend.
- Nessun accesso diretto al database da parte di agenti AI o moduli di terze parti.

---

## 6. Indicatori di successo (cruscotto)

| Metrica | Obiettivo |
| --- | --- |
| Violazioni di confine tra moduli | **0** |
| Duplicazione di codice (`jscpd`) | **< 3 %** |
| Meccanismi di estensione / generatori schema / bus eventi | **1 / 1 / 1** |
| Copertura `domain/` · `application/` | **≥ 90 % · ≥ 80 %** |
| Tabelle tenant con RLS | **100 %** |
| Credenziali predefinite · `float` monetari | **0 · 0** |
| Endpoint coperti da test cross-tenant | **100 %** |
| Frequenza di release semantiche | **ogni 6–8 settimane** |
| Finding di sicurezza critici aperti | **0** |

Le baseline numeriche sono rilevate in Fase 7.0 e riportate in `docs/audit/AUDIT_BASELINE.md`.

---

## 7. Rischi principali

| Rischio | Impatto | Mitigazione |
| --- | --- | --- |
| Refactoring ampio su ≈25 moduli con copertura non uniforme | Regressioni | Characterization test; migrazione un modulo alla volta; rilasci intermedi |
| Regressioni fiscali (IVA, FatturaPA, Intrastat) | Non conformità | Golden file, revisione di un consulente fiscale, verifica delle specifiche ufficiali |
| Over-engineering | Violazione di KISS | ADR con alternativa più semplice; rule of three |
| Dipendenza da pochi manutentori | Continuità | Governance, SDK, documentazione generata, onboarding contributor |
| Percezione di "nessuna novità" durante il freeze | Adozione | Fasi brevi, rilasci frequenti, risultati misurabili e pubblici |

---

## 8. Archivio: Roadmap Q3–Q4 2026 (sintesi storica)

La precedente ROADMAP segnava come completati gli obiettivi di documentazione, Data Model `Sales`/`Purchases`, `InlineEditableTable`, `ProductLookupInput`, Command Palette, scorciatoie, Mobile Card View, i18n IT/EN e Scaffold Engine 6.1–6.4. Non elencava attività aperte; poiché alcune date erano future rispetto all'ultimo aggiornamento, tutte queste voci restano **dichiarate completate, da verificare** nell'attività 7.0.5. Il documento originale è conservato in [`ARCHIVE/ROADMAP_Q3-Q4_2026.md`](ARCHIVE/ROADMAP_Q3-Q4_2026.md); lo storico delle Fasi 0–5 è in [`ARCHIVE/COMPLETED_PHASES.md`](ARCHIVE/COMPLETED_PHASES.md).

---

> Ultimo aggiornamento: 10 Dicembre 2026 | [Specifica Tecnica](TECHNICAL_SPEC_ENTERPRISE.md) | [Torna all'Indice](INDEX.md)
