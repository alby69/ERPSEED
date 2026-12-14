# ERPSeed — Roadmap verso l'Eccellenza Enterprise (2027–2028)

> **Visione:** riferimento open-source per piattaforme ERP modulari: nucleo piccolo e verificabile, moduli indipendenti, contabilità inattaccabile, sicurezza by design, localizzazione come pacchetto.
>
> **Principi:** KISS/Unix · DRY (una sola fonte per verità) · disaccoppiamento verificato da CI · monolite modulare prima di ogni estrazione in servizio.
>
> **Specifica:** [`TECHNICAL_SPEC_ENTERPRISE.md`](TECHNICAL_SPEC_ENTERPRISE.md); sigle `SPEC-xx`, `F-xx`.
> **Stato funzionale:** [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md) · **Storico:** [`CHANGELOG.md`](../CHANGELOG.md), [`ARCHIVE/`](ARCHIVE/).

---

## Governo

> **Feature freeze funzionale fino al termine della Fase 7.** Ammessi solo bugfix, sicurezza e interventi previsti da questa roadmap.
> **Ogni PR deve lasciare la base di codice più piccola o più semplice** — meno righe, duplicazioni, dipendenze — oppure motivare l'eccezione con un ADR.

**Anti-obiettivi KISS**

- Nessun nuovo modulo funzionale prima del termine della Fase 7.
- Nessun secondo meccanismo di estensione, generazione di schema o notifica eventi.
- Nessun microservizio prematuro; estrazione solo con porte/eventi puliti + ADR.
- Nessuna astrazione prima del **terzo uso reale** (*rule of three*).
- Nessuna logica fiscale o contabile nel frontend.
- Nessun accesso diretto al database da agenti AI o moduli terzi.

---

## Panoramica fasi

| Fase | Periodo | Tema | Esito misurabile |
| --- | --- | --- | --- |
| **7** | Q1 – Q2 2027 | **Fondamenta di disaccoppiamento** | 0 violazioni di confine; 1 meccanismo di estensione; 1 bus eventi |
| **8** | Q2 – Q3 2027 | **Sicurezza e multi-tenancy enterprise** | RLS 100 %; test cross-tenant su ogni endpoint; SSO/MFA |
| **9** | Q3 – Q4 2027 | **Nucleo finanziario e localizzazione** | `Money` ovunque; ledger immutabile; `l10n_it` separato |
| **10** | Q4 2027 – Q1 2028 | **Scala, osservabilità, operatività** | SLO misurati; Kubernetes HA; DR testato |
| **11** | Q1 – Q2 2028 | **Piattaforma ed ecosistema** | SDK; moduli firmati; API `/api/v1` stabile |
| **12** | Q2 – Q3 2028 | **Riferimento di settore** | Release LTS; audit esterno; benchmark |

Fase 7.0 prepara baseline e sicurezza minime. Date indicative, ricalibrate con i dati di audit.

---

## Fase 7.0 — Quick win e Audit di baseline

- [x] Niente `admin123` / `admin@erpseed.org`; `erpseed bootstrap` per primo admin. (F-05, SPEC-08)
- [x] Scansione segreti `gitleaks`, storico e worktree. (SPEC-08)
- [x] Audit A1–A11 in [`docs/audit/AUDIT_BASELINE.md`](audit/AUDIT_BASELINE.md). (§9 spec)
- [x] `import-linter` con baseline che non può crescere; baseline confini a **0**. (SPEC-02)
- [x] Riallineare ROADMAP / IMPLEMENTATION_PLAN; `DOC_LOG.md` unito in `CHANGELOG.md`. (F-15, SPEC-14)
- [ ] Descrizione, topic, `SECURITY.md`, `CONTRIBUTING.md`, template issue/PR; restano descrizione/topic GitHub. (F-16)
- [x] PostgreSQL unico in sviluppo e CI; compose + CI. (F-11, SPEC-09)

**DoD:** baseline numerica pubblicata; nessuna credenziale predefinita; CI blocca nuove violazioni di confine.

---

## Fase 7 — Fondamenta di Disaccoppiamento

*Obiettivo: struttura semplice, un solo posto per ogni cosa, confini imposti da macchina.*

### 7.1 Kernel e composition root (SPEC-01, SPEC-02) — completata

- [x] `backend/kernel/`: eventi, comandi, `Money`, `Result`, errori, clock, ID; `backend/app/` composition root.
- [x] `manifest.yaml` per tutti i **39** moduli; dipendenze, versioni, cicli; registro `ModuleRegistry`.
- [x] CLI `erpseed modules list|enable|disable|graph`; grafo `text` e `mermaid`.
- [x] `erpseed modules list|enable|disable|graph`; grafo `text` e `mermaid`.
- [x] Test che impediscono moduli senza manifesto.
- [x] **Grafo reale aciclico:** test scansiona import `backend.modules`; il `ModuleRegistry` rifiuta cicli di `requires`.
- [x] Test verifica che ogni import cross-modulo di produzione sia dichiarato in `requires` / `optional`.
- [x] Cicli rotti senza schema breaking: `entities ↔ sales`, `entities ↔ purchases`, `projects ↔ users`; adapter sales/purchases spostati fuori dai moduli di origine; `project_members` resta di proprietà di `projects`.
- [x] Caricamento esclusivamente tramite registro: i blueprint sono dichiarati in `api.blueprints` di ogni `manifest.yaml` e registrati dal `CompositionRoot`; nessun blueprint di modulo in `backend/__init__.py`.
- [x] `enable` / `disable` pilota il caricamento selettivo dei moduli: blueprint, listener ed eventuali `plugin.py` dei moduli disabilitati non vengono caricati.

### 7.2 Consolidamento strutturale (SPEC-03)

**Completato**

- [x] `backend/models/`, `backend/models.py`, `backend/plugins/` rimossi; modelli SQLAlchemy in `<modulo>/infrastructure/models.py`.
- [x] Accounting, HR, Inventory sono moduli standard; lifecycle opzionale in `backend.app.plugin_registry`.
- [x] Un solo `inventory`; boundary `backend.models` / `backend.plugins` **0**.
- [x] Legacy `Modulo` / `ModuloAttivato` rimossi; seed usa `ModuleDefinition` + `TenantModule`; niente drop implicito di tabelle su DB esistenti.
- [x] **Module + inventory:** `inventory` è un unico modulo con `infrastructure/models.py` e `api.blueprints`; `backend/plugins/` non esiste più e il lifecycle opzionale è in `backend/app/plugin_registry.py`.

**Aperto**

- [ ] **Un solo concetto `Module` / `Modulo`**, target `ModuleRecord`, inclusi `Module`, `ModuleDefinition`, `TenantModule`, `Module` low-code; nomenclatura inglese.
- [ ] Layout uniforme `domain/ application/ adapters/ migrations/ tests/` (oggi prevalentemente `infrastructure/`, molti moduli senza tutte le directory).
- [ ] Ordine migrazione: foglie → centro (`products`, `entities` → `inventory` → `sales` / `purchases` → `invoicing`).

### 7.3 Comunicazione tra moduli (SPEC-05) — completata

- [x] Porte `Protocol`, eventi di dominio + **outbox transazionale**; eventi inviati solo da producer/trigger, relay.
- [x] **Bus unico** `kernel.event_bus.EventBus`; `shared.events` / `core.event_bus` shim; singleton.
- [x] Webhook, workflow, audit, cache invalidation, read model, sales consumer sullo stesso bus; `run_once`; idempotenza `processed_event`.
- [x] Envelope versionato + contratti `contracts/events/<event_type>@1.json`; breaking `@2`.
- [x] Sales, Products, Purchases, Tax + outbox; consumer wildcard; correlation/causation; tenant policy.
- [x] Relay `flask outbox-relay`, `relay_once`, `relay_periodically`, `--limit`, `--interval`, `--max-runs`, cron/systemd; at-least-once.

Dettagli storici e conteggi in `CHANGELOG`; decisione [ADR 0004](adr/0004-domain-events-single-bus.md).

### 7.4 Fonte unica dello schema (SPEC-04) — completata

- [x] `backend/schema/`; compilatore puro `SchemaSpec → CompiledArtifacts`; `compile_schema`, `apply_schema`, `apply_runtime`.
- [x] Build-time / runtime; modello, API/scaffolding, migration, JSON Schema, TypeScript, UI, runtime registration.
- [x] `scaffold`, `builder`, `dynamic_api`, `core.scaffold`, `scaffold_from_yaml`, `scaffold_module`, `BuilderService`, `POST /api/v1/builder/scaffold`, Dynamic API = adapter; **niente secondo compilatore**.
- [x] CLI `erpseed schema apply`, `python -m backend.cli schema apply`, `python erpseed schema apply`, `erpseed`, `erpseed.cmd`.
- [x] Campi custom per-tenant `custom_per_tenant`, JSONB `custom_fields`, GIN `jsonb_path_ops`, typed extension tables.
- [x] Contratti `test_schema_compiler`; ADR [0003](adr/0003-schema-fonte-unica.md).

### 7.5 Frontend senza logica di dominio (SPEC-10) — completata

- [x] Client TypeScript da OpenAPI; `@erpseed/cashrec`; no calcoli fiscali/importi nel frontend; schema-driven rendering.
- [x] Client `frontend/src/api/generated`, `openapi-fetch`, `@erpseed/cashrec`, `GenericCrudPage`, hook `useDocumentTotals`.
- [x] Totali documento backend `calculate_document_totals`, `Decimal`, `ROUND_HALF_UP`, sconti/imponibile/IVA/totale per riga e documento, `tax_id`, `tax_rate`.
- [x] `POST /api/v1/documents/preview-totals`; rendering `subtotal`, `discount`, `taxable`, `vat`, `total`; no `InlineEditableTable` locale.
- [x] `cashrec`, `CashRecTool`, `frontend/src/lib/cashrec` shim.

### 7.6 Igiene del codice KISS/DRY (SPEC-02, SPEC-13) — parziale

**Completato**

- [x] `ruff` + complessità ≤ 10; `mypy --strict` su `kernel` / `domain`; `vulture`; `import-linter`; CI.
- [x] 4 contratti attivi: kernel independent, domain pure, schema compiler pure, leaf modules independent; boundary **0**.
- [x] Characterization test; domini `sales`, `purchases`, `products`, `invoicing`, `tax`; domain **98 %**.
- [x] Bugfix emersi: IVA doppia in `SalesInvoice.calculate_totals`; parsing date `SalesInvoice.from_dict`.
- [x] Legacy `Modulo` / `ModuloAttivato` rimossi; **298 `backend.tests` + `backend.shared.events` verdi.**
- [x] `jscpd` full-repo **< 3 %**; misura attuale: **2.91 %** (201 clone, 1.613 righe duplicate su 55.521). Duplicazioni rimosse in `workflow_service`, `custom_modules`, `builder/sys_api`, `orm/environment`, `ai/service`, `ai/tool_executors`, `entities/indirizzo_geografico`, `module_api`, `scaffold/commands` e fixture/test helper condivisi.

**Aperto**

- [ ] `ruff` + `mypy` full-repo.
- [ ] Riduzione LOC backend **−15 %** a parità di funzioni; misura attuale: **54.378** righe Python (`backend/`, senza `__pycache__`), circa **−4,4 %** dal baseline 56.899.
- [ ] `vulture`, complessità, coverage applicati modulo per modulo oltre al perimetro kernel/domain.
- [ ] *Characterization test* per ogni modulo prima di toccarlo (regola per i nuovi incrementi, non tutto il repo già migrato).

### Definition of Done Fase 7

- [x] 0 violazioni `import-linter`; baseline azzerata
- [x] `backend/models/` rimosso
- [x] `backend/plugins/` rimosso
- [x] 1 solo bus eventi; 1 solo compilatore di schema
- [x] Duplicazione `jscpd` **< 3 %** (misurata **2.91 %**)
- [ ] Righe backend **−15 %** a parità di funzioni (misurato circa **−4,4 %**)
- [x] Copertura `domain/` ≥ 90 % sui moduli migrati
- [x] Dipendenze reali acicliche; import cross-modulo dichiarati in `requires` / `optional`
- [ ] Consolidamento `Module` / `Modulo`, layout uniforme

---

## Fase 8 — Sicurezza e Multi-tenancy Enterprise

| # | Attività | Rif. |
| --- | --- | --- |
| 8.1 | **Row-Level Security** PostgreSQL su tutte le tabelle con `tenant_id`; `FORCE ROW LEVEL SECURITY`; ruolo senza `BYPASSRLS`; `SET LOCAL app.tenant_id` | SPEC-08 |
| 8.2 | Tenant da **claim JWT**; header/sottodominio coerenti o 403 | F-04 |
| 8.3 | **Suite di isolamento cross-tenant** generata dal registro route; 100 % endpoint | SPEC-08 |
| 8.4 | SSO OIDC/SAML; MFA TOTP/WebAuthn; rotazione/revoca refresh token | SPEC-08 |
| 8.5 | RBAC + ABAC; sicurezza a livello di campo | SPEC-08 |
| 8.6 | Audit log append-only con catena di hash; export SIEM | SPEC-08 |
| 8.7 | Supply chain: SBOM CycloneDX; `pip-audit` / `npm audit`; CodeQL/Semgrep; immagini firmate | SPEC-08 |
| 8.8 | GDPR: registro trattamenti; export/anonimizzazione dati personali | SPEC-08 |
| 8.9 | Sostituzione `eventlet` con runtime supportato (ADR 0009) | F-14 |

**DoD:** RLS su 100 % tabelle tenant; 0 accessi cross-tenant; 0 finding critici; `SECURITY.md` operativo.

---

## Fase 9 — Nucleo Finanziario e Localizzazione

| # | Attività | Rif. |
| --- | --- | --- |
| 9.1 | `Money(amount, currency)`, `Decimal`, `NUMERIC(19,4)`, arrotondamento esplicito, CI contro `float` monetari | F-09, SPEC-06 |
| 9.2 | Modulo `ledger`: partita doppia immutabile, storni, periodi chiudibili, vincoli DB di quadratura | SPEC-06 |
| 9.3 | **Posting engine** regole dichiarative YAML da eventi vendite/acquisti/magazzino/payroll | SPEC-06 |
| 9.4 | Hypothesis: `Σ dare = Σ avere`; saldi a data arbitraria | SPEC-06 |
| 9.5 | Estrazione `l10n_it`: FatturaPA, IVA, Intrastat, Ri.Ba., piano conti, termini pagamento | F-07, SPEC-07 |
| 9.6 | Porte `TaxEnginePort`, `EInvoicePort`, `ChartOfAccountsProvider` nel core | SPEC-07 |
| 9.7 | Versioni schema FatturaPA/SdI verificate contro specifiche ufficiali; configurazione non costanti | SPEC-07 |
| 9.8 | EN 16931 / Peppol; secondo pacchetto (`l10n_de` / `l10n_fr`) per validare astrazione | SPEC-07 |

**DoD:** funziona senza `l10n_it`; golden file approvati da consulente; zero `float` monetari.

---

## Fase 10 — Scala, Osservabilità, Operatività

| # | Attività | Rif. |
| --- | --- | --- |
| 10.1 | Log JSON; OpenTelemetry tracce + metriche; `correlation_id` API→comando→evento→consumer | SPEC-11 |
| 10.2 | `/health/live`, `/health/ready`, metriche RED per modulo | SPEC-11 |
| 10.3 | Job asincroni PDF/import/export/MRP/riconciliazioni/SdI; retry, backoff, DLQ | SPEC-11 |
| 10.4 | `Idempotency-Key` su creazioni documento | SPEC-11 |
| 10.5 | Migrazioni per modulo; *expand → migrate → contract*; test upgrade CI | SPEC-09 |
| 10.6 | Partizionamento tabelle ad alto volume; budget query; rilevamento N+1 | SPEC-09 |
| 10.7 | Benchmark riproducibili k6/Locust; SLO calibrati | §7 spec |
| 10.8 | Immagini non-root; chart Helm; Kubernetes HA | SPEC-11 |
| 10.9 | Backup/restore testati; RPO/RTO; runbook incidenti | SPEC-11 |

**DoD:** SLO in CI/benchmark; backup ripristinato; deploy HA riproducibile.

---

## Fase 11 — Piattaforma ed Ecosistema

| # | Attività | Rif. |
| --- | --- | --- |
| 11.1 | API `/api/v1` stabile: cursore, filtri uniformi, ETag/`If-Match`, deprecazione ≥12 mesi + `Sunset` | SPEC-12 |
| 11.2 | SDK `erpseed module new`; manifest, test contratto, CI | SPEC-12 |
| 11.3 | Moduli firmati: manifest + SBOM + firma; permessi applicati runtime | SPEC-12 |
| 11.4 | Marketplace come canale di distribuzione dello stesso formato modulo | SPEC-03/12 |
| 11.5 | Connettori adapter: banche PSD2/CBI, corrieri, e-commerce, SdI | SPEC-12 |
| 11.6 | AgentMesh sulle stesse API/porte; permessi delegante; audit; approvazione umana scritture sensibili | SPEC-12 |
| 11.7 | Documentazione generata: OpenAPI, grafo moduli, catalogo eventi | SPEC-14 |

**DoD:** contributor esterno pubblica modulo funzionante con sola documentazione.

---

## Fase 12 — Riferimento di Settore

| # | Attività | Rif. |
| --- | --- | --- |
| 12.1 | Release 1.0 LTS; SemVer; supporto prodotto/moduli | SPEC-14 |
| 12.2 | Audit sicurezza esterno + penetration test; report pubblico | SPEC-08 |
| 12.3 | Percorso ISO/IEC 27001; SOC 2 per distribuzioni gestite | — |
| 12.4 | Benchmark e case study O2C/P2P con dati sintetici | SPEC-13 |
| 12.5 | Demo, sito documentazione, `GOVERNANCE.md`, programma contributor | SPEC-14 |
| 12.6 | WCAG 2.2 AA; localizzazione oltre IT/EN | SPEC-10 |

**DoD:** Release 1.0 LTS; ≥3 moduli terzi; audit esterno senza finding critici.

---

## Indicatori di successo

| Metrica | Obiettivo |
| --- | --- |
| Violazioni di confine | **0** |
| Duplicazione `jscpd` | **< 3 %** |
| Estensione / generatori schema / bus eventi | **1 / 1 / 1** |
| Coverage `domain/` · `application/` | **≥90 % · ≥80 %** |
| Tabelle tenant con RLS | **100 %** |
| Credenziali predefinite · `float` monetari | **0 · 0** |
| Endpoint cross-tenant | **100 %** |
| Release semantiche | **ogni 6–8 settimane** |
| Finding sicurezza critici aperti | **0** |

Baseline Fase 7.0 in [`docs/audit/AUDIT_BASELINE.md`](audit/AUDIT_BASELINE.md).

---

## Rischi principali

| Rischio | Mitigazione |
| --- | --- |
| Refactoring ampio con coverage non uniforme | Characterization test; un modulo alla volta; rilasci intermedi |
| Regressioni fiscali (IVA, FatturaPA, Intrastat) | Golden file; revisione consulente; specifiche ufficiali |
| Over-engineering | ADR con alternativa più semplice; rule of three |
| Pochi manutentori | Governance; documentazione; onboarding; SDK |
| Freeze percepito come nessuna novità | Fasi brevi; rilasci frequenti; risultati misurabili |

---

## Archivio

- Roadmap Q3–Q4 2026: [`ARCHIVE/ROADMAP_Q3-Q4_2026.md`](ARCHIVE/ROADMAP_Q3-Q4_2026.md)
- Fasi 0–5: [`ARCHIVE/COMPLETED_PHASES.md`](ARCHIVE/COMPLETED_PHASES.md)
- Cambiamenti verificati: [`CHANGELOG.md`](../CHANGELOG.md)

---

> Ultimo aggiornamento: 14 Dicembre 2026 | [Specifica Tecnica](TECHNICAL_SPEC_ENTERPRISE.md) | [Torna all'Indice](INDEX.md)
