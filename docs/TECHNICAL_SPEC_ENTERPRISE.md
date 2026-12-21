# ERPSeed — Specifica Tecnica: Disaccoppiamento ed Eccellenza Enterprise

| Campo | Valore |
| --- | --- |
| **Documento** | `docs/TECHNICAL_SPEC_ENTERPRISE.md` |
| **Stato** | Specifica attiva; Fasi 7.0–7.3 completate, restante roadmap 7.4+ verificata in [ROADMAP](ROADMAP.md) |
| **Data baseline** | 9 Dicembre 2026 |
| **Ultima verifica Fase 7.3** | 10 Dicembre 2026 — **254 passed**, boundary **0**, `openapi.json` ripristinato |
| **Principi guida** | KISS · Filosofia Unix · DRY · Disaccoppiamento |
| **Obiettivo** | Portare ERPSeed a riferimento open-source per piattaforme ERP enterprise |

---

## Stato corrente (sintesi; la roadmap è autoritativa)

- **Fase 7.0:** audit baseline, controlli confini, documentazione, no credenziali admin, PostgreSQL CI; punti residui in roadmap (es. GitHub metadata).
- **Fase 7.1:** `backend/kernel`, `backend/app`, `ModuleRegistry`, manifest, CLI moduli, composition root; Fase 7.2 ha rimosso modelli/plugin legacy.
- **Fase 7.2:** modelli proprietari per modulo, `backend/models*` / `backend/plugins` rimossi, `backend.plugins` / `backend.models` vietati; `inventory` unico; `Modulo`/`ModuloAttivato`, `ModuleDefinition` e `TenantModule` fusi in `ModuleRecord` + `TenantModuleRecord` (tabella `modules` preservata); restano aperti il layout uniforme e l'ordine di migrazione foglie → centro.
- **Fase 7.3:** porte `Protocol`, outbox transazionale, eventi Sales/Products/Purchases/Tax, `outbox_event`, `processed_event`, consumer unici + idempotenza, relay schedulato, contratti eventi versionati, policy tenant, scaffold CQRS. [ADR 0004](adr/0004-domain-events-single-bus.md).
- **Fase 7.4 / 7.5:** completate (compilatore schema unico e frontend senza logica di dominio).
- **Fase 7.6:** parziale; duplicazione `jscpd` full-repo scesa a **2.91 %** (< 3 %), suite **298 passed**, route **363** e tabelle **132** invariate. Restano aperti `ruff`/`mypy` full-repo, riduzione LOC −15 % (oggi circa −4,4 %) e `vulture`/coverage modulo per modulo. Fase 8.1 parziale (contesto RLS transazionale + policy SQL; resta la separazione dei ruoli per login/provisioning), 8.2 completata (tenant da claim JWT con 403 su header/sottodominio incoerenti), 8.3-8.9 aperte. Restano aperti anche `Money` ovunque, ledger immutabile, `contracts/events` per migrazione automatica client, relay exactly-once: consegna outbox at-least-once + consumer idempotenti.
- Contratto eventi corrente non richiede nuovi eventi temporanei di test; i contratti `@1` pubblici vivono in `contracts/events/`, breaking change `@2`.

---

## 0. Ambito e limiti dell'analisi originale

**Fonti effettivamente lette:** `README.md` e `docs/ROADMAP.md` del branch `main` (198 commit) alla redazione originale. Sorgenti `backend/`, `frontend/`, `docs/ARCHITECTURE.md`, `docs/IMPLEMENTATION_PLAN.md`, `docs/SCAFFOLD_ENGINE_PROPOSAL.md`, CI e Docker Compose sono stati verificati nell'audit Fase 7 e nell'ottimizzazione documentale del 10 Dicembre 2026.

Ogni evidenza è quindi classificata:

- **[OSS]** — osservato direttamente in README/ROADMAP.
- **[IPO]** — ipotesi dedotta dalla struttura dichiarata. **Va verificata nel codice prima di pianificare l'intervento** (vedi §9, "Audit di conferma").

Le specifiche (§5–§7) sono formulate in modo da restare valide anche se alcune ipotesi si rivelassero errate.

---

## 1. Sintesi esecutiva

ERPSeed ha già un'ossatura ambiziosa: CQRS per modulo, multi-tenancy, builder low-code, scaffold engine da YAML, workflow, AI, localizzazione italiana (fattura elettronica, IVA, Ri.Ba., Intrastat). Per diventare un riferimento enterprise, la crescita per **aggiunta di funzioni** va sostituita da una crescita per **consolidamento**:

1. **Un solo meccanismo per ogni responsabilità.** Oggi risultano più meccanismi sovrapposti di estensione (modules / plugins / marketplace) e di generazione (dynamic_api / builder / scaffold).
2. **Confini verificati da macchina, non da convenzione.** Moduli indipendenti, comunicazione solo via porte ed eventi, regole imposte in CI.
3. **Nucleo contabile e finanziario inattaccabile.** Money con `Decimal`, partita doppia immutabile, posting via eventi.
4. **Sicurezza e isolamento tenant a livello di database**, non solo di middleware.
5. **Localizzazione come pacchetto separato** (`l10n_it`), così il core è neutro rispetto al paese.
6. **Prova pubblica di qualità:** benchmark riproducibili, test di contratto, SBOM, release semantiche, ADR.

**Regola di governo proposta:** *feature freeze sui nuovi moduli funzionali fino al completamento della Fase 7* della nuova ROADMAP. Ogni riga in meno vale più di una funzione in più.

---

## 2. Stato iniziale Fase 7.0 (baseline originale)

La tabella che segue riflette l'evidenza raccolta all'apertura Fase 7.0, **non** il checklist corrente. Per lo stato verificato vedi sintesi sopra e [ROADMAP](ROADMAP.md).

| Area | Evidenza | Fonte |
| --- | --- | --- |
| Stack | Flask 3, SQLAlchemy, Marshmallow, Flask-Smorest, JWT, PostgreSQL 15, Redis 7, SocketIO+eventlet, React 19 + Vite + Ant Design | [OSS] README |
| Struttura backend | `backend/models/`, `backend/core/`, `backend/modules/` (≈25 moduli), `backend/plugins/`, `backend/seeds/` | [OSS] README |
| Pattern | CQRS e dataclass di dominio per `sales`, `purchases`, `products`, `users`, `projects`, `invoicing` | [OSS] README/ROADMAP |
| Multi-tenant | Middleware con risoluzione da JWT/header/subdomain | [OSS] README |
| Estensibilità | "Module System (plugin CQRS)", directory `plugins/` (Accounting, HR, Inventory), Marketplace | [OSS] README |
| Generazione | `dynamic_api` (CRUD runtime), `builder` (no-code), Scaffold Engine YAML→codice (Fase 6) | [OSS] README/ROADMAP |
| Test | "166+ test" per backend; test frontend con `npm run test:run`; CI GitHub Actions | [OSS] README |
| Dev DB | SQLite in sviluppo, PostgreSQL in produzione | [OSS] README |
| Credenziali di default | `admin@erpseed.org / admin123` documentate nel README | [OSS] README |
| Logica di dominio nel frontend | `frontend/src/lib/cashrec/` — motore CashRec "100% client-side" | [OSS] README |
| Visibilità | 0 stelle, nessuna descrizione/topic/release sul repo | [OSS] GitHub |
| Coerenza ROADMAP | Aggiornata il 10/09/2026 ma dichiara completati obiettivi di Q4 2026 e la Fase 6 (Q1 2027) | [OSS] ROADMAP |

---

## 3. Diagnosi

Severità: 🔴 alta · 🟡 media · 🟢 bassa. Confidenza: [OSS] / [IPO].

| ID | Severità | Rilievo | Conf. | Violazione |
| --- | --- | --- | --- | --- |
| **F-01** [Chiuso Fase 7.2] | 🔴 | Baseline storica; `backend/models/`, `backend/models.py`, `backend/plugins/` rimossi Fase 7.2; modelli nel modulo proprietario. Rischio mitigato; verifica `backend.models` / `backend.plugins`. | [OSS] struttura / [IPO] duplicazione | DRY |
| **F-02** [Parziale Fase 7.2] | 🔴 | `backend.models`, `backend.plugins`, `backend/models/`, `backend/models.py`, `backend/plugins/` rimossi/vietati; `backend.plugin_system` non usato; estensione = **module**; `backend.app.plugin_registry` + `plugin.py` opzionale. `inventory` è un modulo unico; `Modulo`/`ModuloAttivato` legacy rimossi, seed ora usa `ModuleDefinition` + `TenantModule`; consolidamento `Module`, `ModuleDefinition`, `TenantModule` resta aperto. | [OSS] struttura | KISS, DRY |
| **F-03** | 🔴 | Tre generatori: `dynamic_api`, `builder`, scaffold YAML. Senza un'unica fonte di metadati si moltiplicano schemi, validazioni e UI. | [OSS] struttura / [IPO] sovrapposizione | DRY, Unix |
| **F-04** | 🔴 | Isolamento tenant dichiarato a livello di middleware; il tenant può arrivare da header o sottodominio. Se non vincolato al claim JWT e non imposto dal DB, è superficie di data leak. | [OSS] README / [IPO] debolezza | Sicurezza |
| **F-05** [Chiuso Fase 7.0] | 🔴 | Credenziali amministrative predefinite nel README e nei seed. | [OSS] | Sicurezza |
| **F-06** [Mitigato Fase 7.3] | 🟡 | Accoppiamento probabile tra moduli di dominio (es. `sales` ↔ `inventory` ↔ `invoicing` ↔ `vat` ↔ `maturities`) tramite import diretti o accesso ai modelli altrui. | [IPO] | Disaccoppiamento |
| **F-07** | 🟡 | Localizzazione italiana (`fattura_elettronica`, `vat`, `riba`, `maturities`, Intrastat) allo stesso livello dei moduli generici: il core non è neutro rispetto al paese. | [OSS] struttura | Disaccoppiamento |
| **F-08** | 🟡 | Mix lessicale IT/EN nei nomi di dominio (`Soggetto`, `Ruolo`, `Modulo`, `Comune`, `Via` accanto a `Module`, `Tenant`). Manca un *ubiquitous language*. | [OSS] | KISS |
| **F-09** | 🟡 | Possibile uso di tipi non esatti per importi (da verificare: `float` vs `Decimal`/`Numeric`). | [IPO] | Correttezza |
| **F-10** [Chiuso Fase 7.3] | 🟡 | `Webhook System` e `Workflow Automation` (7 event types) rischiano di essere un bus eventi parallelo anziché consumatori di un unico bus di eventi di dominio. | [IPO] | DRY |
| **F-11** | 🟡 | SQLite in sviluppo vs PostgreSQL in produzione: differenze su tipi, lock, JSON, RLS e migrazioni nascondono bug. | [OSS] | Parità ambienti |
| **F-12** | 🟡 | Logica di business nel frontend (`cashrec`) non riusabile né testabile lato server. | [OSS] | Unix, DRY |
| **F-13** [Parziale] | 🟡 | suite test per ~25 moduli e 24 "blocchi ERP": copertura probabilmente non uniforme; test di architettura/contratto introdotti; coverage resta non uniforme. | [OSS] / [IPO] | Qualità |
| **F-14** | 🟢 | `eventlet` per SocketIO: runtime in manutenzione; valutare alternative supportate (gevent o ASGI). | [OSS] stack | Manutenibilità |
| **F-15** [Mitigato] | 🟢 | Igiene documentale: roadmap reali, date coerenti, `DOC_LOG.md` assorbito in `CHANGELOG.md`, `INDEX.md`, archivio, condensazione documenti. | [OSS] | Fiducia |
| **F-16** | 🟢 | Assenza di segnali di progetto maturo: nessuna release, nessuna descrizione/topic, nessun `SECURITY.md`/`CONTRIBUTING.md` visibili. | [OSS] | Adozione |

---

## 4. Principi guida e regole verificabili

Ogni principio è tradotto in una **regola che la CI può far rispettare**.

### 4.1 KISS / Filosofia Unix

| Principio | Regola operativa | Verifica |
| --- | --- | --- |
| Un modulo fa una cosa sola, bene | Un modulo possiede **un aggregato radice** o un sottodominio coeso; > 1 sottodominio → si divide | Review + metrica di coesione |
| Interfacce testuali e componibili | I contratti tra componenti sono **JSON/YAML versionati** (manifest, schema, eventi); ogni capacità esposta anche via CLI `erpseed <modulo> <comando>` | Test contrattuali |
| Un solo modo di fare una cosa | Un solo meccanismo di estensione, un solo generatore, un solo bus eventi | ADR obbligatorio per ogni eccezione |
| Meno codice | **Budget di righe per modulo**; codice morto rimosso (`vulture`) | CI: soglia |
| Output di un componente = input di un altro | Pipeline: `schema.yaml → scaffold → migration + API + UI` | Test end-to-end del generatore |

### 4.2 DRY

| Duplicazione da eliminare | Fonte unica proposta |
| --- | --- |
| Schema dati ripetuto in modello SQLAlchemy, schema Marshmallow, dataclass, tipo frontend, form UI | **Schema dichiarativo** (YAML/JSON Schema) → derivazione di tutto il resto (§6.4) |
| Tipi API nel frontend scritti a mano | Client generato da **OpenAPI** |
| Regole di validazione duplicate client/server | Validazione definita una volta nello schema; il frontend usa JSON Schema generato |
| Logica fiscale replicata | Un solo `TaxEngine` (porta) con implementazione in `l10n_*` |
| Calcolo totali di documento (imponibile, sconto, IVA) in `InlineEditableTable` e nel backend | Calcolo **solo backend** (endpoint `POST /…/preview-totals`); il frontend mostra, non calcola |
| Più sistemi di notifica evento | Un **Domain Event Bus** consumato da webhook, workflow, audit, cache |

### 4.3 Disaccoppiamento

1. **Dipendenze sempre verso il basso e verso le astrazioni** (§5.1).
2. **Un modulo non importa mai le tabelle, i modelli o i repository di un altro modulo.**
3. **Comunicazione inter-modulo solo tramite:** (a) *porte* (interfacce sincrone di sola lettura, `Protocol`) o (b) *eventi di dominio* (asincroni, via outbox).
4. **Il core non conosce i moduli**; i moduli si registrano tramite manifest.
5. **Il dominio non conosce Flask, SQLAlchemy né Redis** (architettura esagonale).

---

## 5. Architettura target

### 5.1 Layering

```
┌──────────────────────────────────────────────────────────────────┐
│  Interfacce       REST/OpenAPI · WebSocket · CLI · Webhook out   │  adapters in ingresso
├──────────────────────────────────────────────────────────────────┤
│  Applicazione     Command/Query handler · Policy · Transazioni   │  orchestrazione
├──────────────────────────────────────────────────────────────────┤
│  Dominio          Aggregati · Value Object · Eventi · Porte      │  puro Python, zero framework
├──────────────────────────────────────────────────────────────────┤
│  Infrastruttura   SQLAlchemy · Redis · Storage · LLM · SdI       │  adapters in uscita
└──────────────────────────────────────────────────────────────────┘
        ▲ le dipendenze puntano SOLO verso l'alto/verso le porte del dominio
```

### 5.2 Composizione per pacchetti

```
backend/
├── kernel/                 # Piccolissimo: event bus, command bus, Money, Result, errori, clock, ids
├── platform/               # Servizi trasversali: auth, tenancy, audit, permessi, storage, jobs
├── modules/                # Un sottodominio per cartella (vedi layout sotto)
├── l10n/                   # Pacchetti di localizzazione: l10n_it/, l10n_de/ ... (opzionali)
├── schema/                 # Fonte unica dello schema + generatori (ex scaffold/builder/dynamic_api)
└── app/                    # Composition root: unica parte che "conosce tutto"
```

Layout interno di un modulo (identico per tutti — *convenzione sopra configurazione*):

```
modules/sales/
├── manifest.yaml           # contratto del modulo (§6.1)
├── domain/                 # entità, value object, eventi, porte (Protocol) — niente framework
├── application/            # commands/, queries/, handlers/, policies
├── adapters/
│   ├── api/                # route + schema di I/O
│   ├── persistence/        # repository SQLAlchemy, mapping
│   └── ports_impl/         # implementazioni delle porte esposte ad altri moduli
├── migrations/             # migrazioni del solo modulo
├── i18n/                   # messaggi
└── tests/                  # unit · integration · contract
```

---

## 6. Specifiche tecniche

Ogni specifica ha: **ID**, **requisito**, **criteri di accettazione (AC)**. I requisiti sono formulati con MUST/SHOULD (RFC 2119).

### 6.1 SPEC-01 — Manifest e registro dei moduli

**Requisito.** Ogni modulo MUST dichiarare un `manifest.yaml` ed essere caricato esclusivamente tramite il registro.

```yaml
# modules/sales/manifest.yaml
name: sales
version: 1.4.0
api_version: 1            # versione del contratto kernel/platform
requires:
  - products@^1
  - entities@^1
optional:
  - inventory@^1          # degrada senza errore se assente
provides:
  ports:
    - SalesOrderReadPort@1
  events:
    - sales.order.confirmed@1
    - sales.order.cancelled@1
consumes:
  events:
    - inventory.stock.reserved@1
permissions:
  - sales.order.read
  - sales.order.write
migrations: migrations/
```

**AC.**
- Il registro risolve le dipendenze in ordine topologico e **fallisce all'avvio** su cicli o versioni incompatibili.
- Un modulo non dichiarato in `requires/optional` non è importabile da un altro (SPEC-02).
- `erpseed modules list|enable|disable|graph` funziona da CLI e produce il grafo delle dipendenze (testo/Mermaid).
- `enable`/`disable` persistono lo stato globale in `backend/instance/modules.yaml` (override: `ERPSEED_MODULES_STATE`); il composition root rilegge e valida lo stato all'avvio.

**Blueprint.** Ogni modulo dichiara i propri adapter HTTP nel manifest, così il composition root li carica solo se il modulo è abilitato:

```yaml
api:
  blueprints:
    - module: backend.modules.sales.api.rest_api
      name: api_sales
      url_prefix: /api/v1/sales
```

`name`, `attribute` (default `blp`) e `url_prefix` sono opzionali. Il registro rifiuta import path esterni al package del modulo. I blueprint core restano registrati dal composition root; `backend/__init__.py` non contiene più blueprint dei moduli.

### 6.2 SPEC-02 — Confini imposti da CI (fitness functions)

**Requisito.** I confini architetturali MUST essere verificati automaticamente a ogni PR.

```ini
# .importlinter
[importlinter]
root_package = backend

[importlinter:contract:layers]
name = Layering a quattro livelli
type = layers
layers =
    backend.app
    backend.modules
    backend.platform
    backend.kernel

[importlinter:contract:modules-independent]
name = I moduli non si importano a vicenda
type = independence
modules =
    backend.modules.sales
    backend.modules.purchases
    backend.modules.inventory
    backend.modules.invoicing
    # ... uno per modulo

[importlinter:contract:domain-pure]
name = Il dominio non dipende da framework
type = forbidden
source_modules = backend.modules.*.domain
forbidden_modules =
    flask
    sqlalchemy
    redis
```

**AC.**
- La CI fallisce su ogni violazione; zero eccezioni senza ADR.
- Si introduce anche il linting delle regole KISS: `ruff` (sostituisce/affianca `flake8`), `mypy --strict` sul `kernel` e sul `domain`, `vulture` per codice morto, soglia di complessità ciclomatica (≤ 10 per funzione).

### 6.3 SPEC-03 — Consolidamento strutturale (elimina F-01, F-02)

**Requisito.** Esiste **un solo** posto per ogni cosa.

| Azione | Dettaglio |
| --- | --- |
| Eliminare `backend/models/` | Ogni modello migra nel modulo proprietario (`adapters/persistence/`). Nessun modello "globale". |
| Unificare `plugins/` e `modules/` | `plugins/` viene **abolito**: Accounting, HR, Inventory diventano moduli standard con manifest. |
| Un solo concetto "Modulo" | Fondere `Module` e `Modulo` (core/models) in `ModuleRecord` (stato di abilitazione per tenant); nomenclatura solo inglese. `Modulo` legacy rimosso; `ModuleDefinition` + `TenantModule` oggi separati. |
| Un solo `inventory` | Eliminare la duplicazione modulo/plugin. |
| Marketplace | Diventa un **canale di distribuzione** dello stesso formato di modulo (SPEC-12), non un secondo meccanismo. |

**AC.**
- `backend/models/` e `backend/plugins/` non esistono più.
- Nessuna tabella è definita fuori dal modulo proprietario (test automatico sui metadati SQLAlchemy).
- Strategia di migrazione: *strangler fig* (§8) con *re-export* temporanei marcati `DeprecationWarning` per 1 release.

### 6.4 SPEC-04 — Fonte unica dello schema (elimina F-03)

**Requisito.** Esiste **un solo formato dichiarativo** (estensione dello YAML dello Scaffold Engine) da cui derivano tutti gli artefatti. Builder (runtime) e Scaffold (build-time) sono **due modalità dello stesso compilatore**.

```
              schema.yaml  (fonte unica, versionata)
                   │
        ┌──────────┼───────────────┬──────────────┬─────────────┐
        ▼          ▼               ▼              ▼             ▼
  SQLAlchemy   Marshmallow /   Migrazione     JSON Schema   Client TS +
   mapping     OpenAPI        Alembic        (validazione   form/colonne
                                              condivisa)     UI (React)
```

| Modalità | Uso | Garanzia |
| --- | --- | --- |
| **Build-time** (scaffold) | Moduli "core" e verticali: genera codice leggibile, rivisto, versionato | Codice ispezionabile e testabile |
| **Runtime** (builder/dynamic_api) | Estensioni per-tenant (campi custom, modelli utente) | Stessa pipeline, risultato interpretato |

**Requisiti.**
- Il compilatore dello schema MUST essere una **funzione pura** `schema → artefatti` (testabile con golden file).
- `dynamic_api` MUST consumare lo stesso modello interno di schema; vietato un secondo parser.
- I campi custom per-tenant MUST usare colonne JSONB indicizzate o tabelle di estensione tipizzate — mai DDL runtime non controllato su tabelle core.

**AC.**
- Modificare un campo nello schema aggiorna modello, API, migrazione e UI con **un solo comando** (`erpseed schema apply`).
- Test *round-trip*: schema → artefatti → introspezione → schema equivalente.

### 6.5 SPEC-05 — Comunicazione tra moduli: porte ed eventi (risolve F-06, F-10)

**Porte (sincrone, sola lettura).**

```python
# modules/inventory/domain/ports.py  (contratto pubblicato dal modulo)
from typing import Protocol
from decimal import Decimal
from uuid import UUID

class StockAvailabilityPort(Protocol):
    def available_qty(self, product_id: UUID, warehouse_id: UUID) -> Decimal: ...
```

Il modulo `sales` dipende dal **Protocol**, mai dall'implementazione né dalle tabelle di `inventory`. L'implementazione è iniettata dal composition root (`app/`).

**Eventi (asincroni, per le scritture e le reazioni).**

```json
{
  "id": "0c1d…",
  "type": "sales.order.confirmed",
  "version": 1,
  "tenant_id": "…",
  "occurred_at": "2027-02-01T10:15:00Z",
  "correlation_id": "…",
  "causation_id": "…",
  "actor": {"type": "user", "id": "…"},
  "payload": { "order_id": "…", "lines": [ … ] }
}
```

**Outbox transazionale** (garantisce consegna *at-least-once* senza transazioni distribuite):

```sql
CREATE TABLE outbox_event (
  id            UUID PRIMARY KEY,
  tenant_id     UUID NOT NULL,
  aggregate     TEXT NOT NULL,
  event_type    TEXT NOT NULL,
  event_version INT  NOT NULL,
  payload       JSONB NOT NULL,
  occurred_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
  published_at  TIMESTAMPTZ
);
CREATE INDEX ON outbox_event (published_at) WHERE published_at IS NULL;
```

**Requisiti.**
- Evento e modifica di stato MUST essere scritti nella **stessa transazione**.
- I consumer MUST essere **idempotenti** (tabella `processed_event(consumer, event_id)`).
- **Webhook, Workflow, Audit, invalidazione cache** MUST essere *consumer* dello stesso bus; si elimina qualsiasi bus parallelo.
- Gli eventi sono **contratti pubblici versionati**: breaking change = nuova versione (`@2`) con periodo di coesistenza.

**AC.**
- Test di contratto per ogni evento pubblicato (schema JSON in `contracts/events/`).
- Nessun `import` tra moduli di dominio (verificato da SPEC-02).
- Caso di prova: confermare un ordine con `inventory` disabilitato non fallisce (degrado controllato).

### 6.6 SPEC-06 — Nucleo finanziario: Money e Ledger

**Requisito.**
- Tutti gli importi MUST usare `Decimal` / `NUMERIC(19,4)` e il value object `Money(amount, currency)`; vietato `float` per valori monetari (regola `ruff` custom + test).
- Arrotondamento **esplicito e configurabile** (per valuta, per riga/documento), mai implicito.
- Introdurre un modulo `ledger` (contabilità generale) **indipendente dal dominio fiscale**:
  - Registrazioni a partita doppia **immutabili** (append-only); le correzioni sono storni.
  - Ogni scrittura quadra (dare = avere) — vincolo applicativo **e** trigger/constraint DB.
  - Periodi contabili con chiusura; nessuna scrittura in periodo chiuso.
- `sales`, `purchases`, `inventory`, `payroll` MUST **pubblicare eventi**; un *posting engine* nel `ledger` li traduce in registrazioni tramite **regole di contabilizzazione dichiarative** (YAML), non via chiamate dirette.

**AC.**
- Test di proprietà (Hypothesis): per qualunque sequenza di eventi, `Σ dare = Σ avere` e il bilancio di verifica quadra.
- Ricostruzione del saldo di qualsiasi conto a una data passata dal solo journal.

### 6.7 SPEC-07 — Localizzazione come pacchetto (risolve F-07)

**Requisito.** Il core è neutro. Le specificità fiscali vivono in pacchetti `l10n_<paese>`.

```
l10n/l10n_it/
├── manifest.yaml
├── chart_of_accounts.yaml      # piano dei conti italiano
├── taxes.yaml                  # aliquote, esenzioni, reverse charge, split payment
├── payment_terms.yaml
├── adapters/
│   ├── einvoice_fatturapa/     # XML FatturaPA + invio a SdI (via adapter)
│   ├── vat_registers/          # registri e liquidazione IVA
│   ├── intrastat/
│   └── riba/
└── tests/
```

**Requisiti.**
- Il core definisce porte `TaxEnginePort`, `EInvoicePort`, `ChartOfAccountsProvider`; `l10n_it` le implementa.
- `fattura_elettronica`, `vat`, `riba`, `maturities` (parti fiscali), Intrastat migrano in `l10n_it`.
- Le versioni dello schema FatturaPA e delle specifiche tecniche SdI MUST essere **configurabili e verificate contro le specifiche ufficiali vigenti** (verifica periodica; non cablate nel codice).
- Predisporre il modello documentale per EN 16931 / Peppol, per l'interoperabilità europea.

**AC.** Avviare ERPSeed senza `l10n_it` abilitato produce un ERP funzionante (vendite, acquisti, magazzino, ledger) senza riferimenti fiscali italiani.

### 6.8 SPEC-08 — Multi-tenancy e sicurezza

**Isolamento a livello DB (difesa in profondità).**

```sql
ALTER TABLE sales_order ENABLE ROW LEVEL SECURITY;
ALTER TABLE sales_order FORCE  ROW LEVEL SECURITY;   -- vale anche per il proprietario
CREATE POLICY tenant_isolation ON sales_order
  USING (tenant_id = current_setting('app.tenant_id')::uuid);
```

L'applicazione imposta `SET LOCAL app.tenant_id = '…'` all'inizio di ogni transazione. Il ruolo applicativo **non** è superuser e non ha `BYPASSRLS`.

**Requisiti.**

| Tema | Requisito |
| --- | --- |
| Risoluzione tenant | Il tenant MUST derivare dal **claim JWT firmato**; header/sottodominio sono ammessi solo se *coerenti* col claim, altrimenti 403 |
| Test di isolamento | Suite che tenta accessi cross-tenant su **ogni endpoint** (generata dal registro delle route) |
| Credenziali | **Nessuna credenziale predefinita**: il primo avvio richiede la creazione dell'admin (CLI `erpseed bootstrap`) con password robusta; rimozione di `admin123` da README e seed |
| AuthN | OIDC/SAML (SSO), MFA TOTP/WebAuthn, rotazione e revoca dei refresh token |
| AuthZ | RBAC per modulo + **ABAC** (attributi: azienda, filiale, importo) + sicurezza a livello di campo |
| Audit | Log **append-only** con catena di hash (tamper-evident), esportabile verso SIEM |
| Segreti | Nessun segreto nel repository; supporto a Vault/KMS; cifratura a livello di campo per dati sensibili |
| Supply chain | SBOM (CycloneDX), scansione dipendenze (`pip-audit`, `npm audit`), SAST (CodeQL/Semgrep), firma immagini container, `SECURITY.md` con processo di disclosure |
| Privacy | Registro dei trattamenti, export e cancellazione/anonimizzazione dati personali (GDPR) |

**AC.** Penetration test interno con report pubblicato; zero finding critici aperti ad ogni release.

### 6.9 SPEC-09 — Dati, migrazioni e parità degli ambienti (risolve F-11)

- PostgreSQL MUST essere il database **in sviluppo, CI e produzione** (SQLite solo per test unitari del dominio che non toccano il DB).
- Migrazioni **per modulo** (Alembic con *branch label* per modulo), applicate nell'ordine del grafo di dipendenze.
- Politica *expand → migrate → contract* per cambi di schema senza downtime.
- Test di migrazione in CI: `upgrade` da zero, `upgrade` dalla release precedente con dati di esempio, `downgrade` ove supportato.
- Partizionamento temporale per tabelle ad alto volume (movimenti di magazzino, journal, audit, outbox).
- Indici verificati con `EXPLAIN` su query critiche; budget di query per richiesta (rilevamento N+1 in test).

### 6.10 SPEC-10 — Frontend: meno codice, nessuna logica di dominio

| Tema | Requisito |
| --- | --- |
| Tipi API | Client TypeScript **generato da OpenAPI**; migrazione graduale a TypeScript (`strict` sui nuovi moduli) |
| Logica di business | Nessuna regola fiscale/contabile nel client. I totali sono calcolati dal backend (endpoint di anteprima, debounced) |
| CashRec | `lib/cashrec` estratto in pacchetto autonomo `@erpseed/cashrec` (puro, senza React) **oppure** portato come modulo backend; mai logica ERP annidata nell'app UI |
| UI da metadati | `GenericCrudPage` MUST essere pilotata dallo stesso schema di SPEC-04; le pagine scritte a mano sono l'eccezione e richiedono motivazione |
| Design system | Token centralizzati già presenti (`theme/tokens.js`): estrarre in pacchetto condiviso con regole di accessibilità |
| Qualità | E2E con Playwright sui flussi critici (ordine→fattura→incasso), test di accessibilità (axe), budget di bundle in CI |
| i18n | Chiavi generate/validate da CI: nessuna chiave mancante tra IT/EN |

### 6.11 SPEC-11 — Osservabilità e operatività

- **Log strutturati** JSON con `tenant_id`, `correlation_id`, `module`, `user_id`.
- **OpenTelemetry** per tracce e metriche; propagazione del `correlation_id` da API → comando → evento → consumer.
- Endpoint `/health/live`, `/health/ready`; metriche RED (rate, errors, duration) per modulo.
- **Job asincroni** (RQ/Celery/Arq su Redis) per PDF, import/export, MRP, riconciliazioni, invio SdI; *retry* con backoff e *dead-letter queue*.
- **Idempotenza:** header `Idempotency-Key` sulle POST che creano documenti.
- Runtime realtime: sostituire `eventlet` con un runtime supportato (gevent o ASGI) — ADR dedicato.
- Backup/restore documentati e **testati** (RPO/RTO dichiarati, §7); runbook per incidenti.
- Packaging: immagini container minimali e non-root; chart **Helm** e *reference deployment* Kubernetes; configurazione solo via variabili d'ambiente (12-factor).

### 6.12 SPEC-12 — Ecosistema: SDK, API pubbliche, marketplace

- **API pubblica versionata** (`/api/v1`), politica di deprecazione (≥ 12 mesi, header `Sunset`), paginazione a cursore standard, filtri e ordinamenti uniformi, ETag/`If-Match` per concorrenza ottimistica.
- **SDK modulo:** `erpseed module new <nome>` genera uno scheletro conforme (manifest, layout, test di contratto, CI).
- **Pacchetto modulo distribuibile:** archivio firmato + manifest + SBOM; verifica di firma prima del caricamento; esecuzione con **permessi dichiarati** (il modulo non ottiene nulla che il manifest non dichiari).
- **Connettori** (banche PSD2/CBI, corrieri, e-commerce, SdI) come moduli adapter con interfacce comuni; nessun connettore nel core.
- **AI/AgentMesh:** gli agenti operano **solo tramite le stesse API/porte/comandi** degli utenti, con permessi dell'utente delegante, audit completo e approvazione umana per le operazioni di scrittura sensibili. Nessun accesso diretto al DB.

### 6.13 SPEC-13 — Qualità, test e fitness functions (risolve F-13)

| Livello | Obiettivo |
| --- | --- |
| Unit del dominio | ≥ 90 % copertura su `domain/`, senza I/O, esecuzione < 1 s per modulo |
| Integrazione | DB reale (Testcontainers/PostgreSQL), ≥ 80 % sulle `application/` |
| Contratto | Schema eventi, porte, OpenAPI: *breaking change* bloccante in CI |
| Property-based | Money, ledger, calcolo imposte, MRP |
| Mutation testing | `mutmut`/`cosmic-ray` su `ledger`, `tax`, `pricing` |
| E2E | Flussi O2C (order-to-cash) e P2P (procure-to-pay) end-to-end |
| Performance | Benchmark riproducibili (k6/Locust) pubblicati per release |
| Architettura | SPEC-02 su ogni PR |

Quality gate di merge: tutti i test, import-linter, tipi, copertura non in calo, nessuna vulnerabilità alta, diff di OpenAPI revisionato.

### 6.14 SPEC-14 — Governance e adozione (risolve F-15, F-16)

- **ADR** in `docs/adr/NNNN-titolo.md` per ogni decisione architetturale (elenco iniziale in §10).
- **ROADMAP viva:** stati reali, date coerenti; niente "100% completato" come stato permanente; un solo documento di stato (`IMPLEMENTATION_PLAN.md` con link dalla ROADMAP). Fondere `DOC_LOG.md` nel `CHANGELOG.md` (formato *Keep a Changelog*).
- **Versionamento semantico** del prodotto e dei moduli; release con note, SBOM e immagini firmate; ramo LTS.
- File di progetto: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `GOVERNANCE.md`, template issue/PR.
- Descrizione, *topic* e sito della documentazione sul repository; demo pubblica con dati sintetici.
- **Documentazione generata** dove possibile (OpenAPI, grafo moduli, catalogo eventi) per evitare derive.

---

## 7. Requisiti non funzionali target (obiettivi iniziali, da calibrare con benchmark)

| Attributo | Obiettivo |
| --- | --- |
| Latenza API (p95, letture semplici) | ≤ 200 ms a 100 utenti concorrenti per tenant |
| Latenza API (p95, creazione documento) | ≤ 500 ms |
| Isolamento tenant | 0 accessi cross-tenant nella suite di test; RLS attiva su 100 % delle tabelle con `tenant_id` |
| Disponibilità (riferimento deployment HA) | 99,9 % |
| RPO / RTO (riferimento) | ≤ 5 min / ≤ 1 h |
| Avvio a freddo | ≤ 30 s |
| Tempo di build CI | ≤ 10 min |
| Upgrade | Migrazione senza downtime con politica expand/contract |

Questi numeri sono **ipotesi di partenza**: vanno validati con i benchmark della Fase 10 prima di essere promessi pubblicamente.

---

## 8. Strategia di migrazione (Strangler Fig)

1. **Congelare** nuove funzionalità (solo bugfix) per la durata della Fase 7.
2. **Mappare** (audit §9) dipendenze reali tra moduli con `import-linter`/`pydeps` e catalogare le violazioni esistenti come *debito noto* in un file `importlinter_baseline`.
3. **Impedire la regressione:** la baseline non può crescere; ogni PR deve ridurla.
4. **Migrare un modulo alla volta**, partendo dalle foglie del grafo (`products`, `entities`) verso il centro (`sales`, `invoicing`).
5. **Re-export di compatibilità** per una release, poi rimozione.
6. **Doppia scrittura temporanea** solo dove indispensabile (outbox ↔ chiamata diretta), con test di equivalenza.
7. Ogni passo è **rilasciabile**: nessuna "big bang rewrite".

**Rischi principali**

| Rischio | Mitigazione |
| --- | --- |
| Refactoring estesi su ≈25 moduli con copertura non uniforme | *Characterization test* prima di toccare un modulo; migrazione modulo per modulo |
| Regressioni fiscali (IVA, FatturaPA) | Golden file di XML/registri; revisione da commercialista/consulente fiscale |
| Over-engineering (violazione di KISS) | ADR con alternativa più semplice; "regola del terzo uso" prima di astrarre |
| Rallentamento percepito (nessuna feature) | Fasi brevi, rilasci frequenti, risultati misurabili (§11) |
| Dipendenza da un solo manutentore | Governance, documentazione, SDK moduli, onboarding contributor |

---

## 9. Audit di conferma (prerequisito della Fase 7)

Da eseguire **prima** di fissare le stime, per confermare o smentire le ipotesi [IPO]:

| # | Verifica | Strumento |
| --- | --- | --- |
| A1 | Elenco duplicati tra `backend/models/*` e `backend/modules/*/domain` | confronto manuale + `jscpd` |
| A2 | Grafo degli import tra moduli e violazioni dei confini | `pydeps`, `import-linter` |
| A3 | Codice duplicato e morto | `jscpd`, `vulture` |
| A4 | Uso di `float` per importi | `ruff` regola custom, grep su `Float` in SQLAlchemy |
| A5 | Come viene risolto il tenant e dove viene applicato il filtro | lettura `TenantMiddleware`; test cross-tenant |
| A6 | Sovrapposizione `dynamic_api` / `builder` / scaffold | lettura codice e `SCAFFOLD_ENGINE_PROPOSAL.md` |
| A7 | Sovrapposizione `plugins/` vs `modules/` vs `core/models/Module,Modulo` | lettura codice |
| A8 | Copertura reale per modulo | `pytest --cov` per pacchetto |
| A9 | Eventi/webhook: quanti meccanismi di notifica esistono | grep su emit/dispatch |
| A10 | Credenziali e segreti nei seed/config | `gitleaks`, `trufflehog` |
| A11 | Metriche iniziali (§11) | script di baseline |

Output atteso: `docs/audit/AUDIT_BASELINE.md` con i numeri di partenza.

---

## 10. ADR da redigere (elenco iniziale)

| ADR | Decisione |
| --- | --- |
| 0001 | Architettura esagonale e layering a 4 livelli |
| 0002 | Un solo meccanismo di estensione: *module* (abolizione plugin) |
| 0003 | Schema dichiarativo come fonte unica (build-time + runtime) |
| 0004 | Eventi di dominio + outbox transazionale come unico bus |
| 0005 | `Decimal`/`Money` e politica di arrotondamento |
| 0006 | Ledger a partita doppia immutabile e posting engine |
| 0007 | Pacchetti di localizzazione `l10n_*` |
| 0008 | Tenant: claim JWT + RLS PostgreSQL |
| 0009 | Runtime realtime (alternativa a `eventlet`) |
| 0010 | Coda job asincroni |
| 0011 | Versionamento API ed eventi, politica di deprecazione |
| 0012 | Lingua del dominio: inglese nel codice, i18n solo in presentazione |

---

## 11. Metriche di successo

| Metrica | Baseline | Obiettivo |
| --- | --- | --- |
| Violazioni di confine tra moduli (import-linter) | da misurare (A2) | **0** |
| Percentuale di codice duplicato (`jscpd`) | 5,04 % (pre-7.6) → **2,91 %** | **< 3 %** |
| Righe totali backend | 56.899 → **54.378** (≈ −4,4 %) | **−15 %** a parità di funzioni |
| Meccanismi di estensione | 3 | **1** |
| Generatori di schema | 3 | **1** (due modalità) |
| Bus eventi | ≥ 2 (ipotesi) | **1** |
| Copertura `domain/` | da misurare | **≥ 90 %** |
| Tabelle con RLS | 0 % (ipotesi) | **100 %** |
| Credenziali predefinite | presenti | **0** |
| Importi in `float` | da misurare (A4) | **0** |
| Test cross-tenant | non dichiarati | **100 % degli endpoint** |
| Release semantiche pubblicate | 0 | **≥ 1 ogni 6–8 settimane** |

---

## 12. Mappa finding → specifiche → fase di ROADMAP

| Finding | Specifica | Fase |
| --- | --- | --- |
| F-01, F-02 | SPEC-03 | Fase 7 |
| F-03 | SPEC-04 | Fase 7 |
| F-06, F-10 | SPEC-02, SPEC-05 | Fase 7 |
| F-04, F-05 | SPEC-08 | Fase 8 (F-05 immediata, ante-Fase 7) |
| F-09 | SPEC-06 | Fase 9 |
| F-07 | SPEC-07 | Fase 9 |
| F-11, F-14 | SPEC-09, SPEC-11 | Fase 8/10 |
| F-12 | SPEC-10 | Fase 7 |
| F-13 | SPEC-13 | Continua (da Fase 7) |
| F-15, F-16 | SPEC-14 | Fase 7 (docs) e Fase 12 |

---

> Documento redatto in base a README e ROADMAP del repository; le ipotesi [IPO] vanno confermate con l'audit del §9. | [Torna alla ROADMAP](ROADMAP.md) | [Torna all'Indice](INDEX.md)
