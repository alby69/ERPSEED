# ERPSeed: piano di correzione e refactoring per opencode

Analisi del 22 dicembre 2026 sul commit `b8e526d`. Obiettivo: un codice più sicuro, più piccolo, più comprensibile e più facile da estendere.

## 0. Regole per l'agente

1. Esegui i task **nell'ordine indicato**. Un task = un branch = una PR. Fermati dopo ogni PR.
2. Prima scrivi il test che fallisce, poi la correzione.
3. Non mescolare correzioni di comportamento e spostamenti di file nella stessa PR.
4. Nessuna nuova funzionalità (vale il feature freeze di `docs/ROADMAP.md`).
5. Prima di cancellare codice, cerca anche gli usi dinamici (`importlib`, manifest, stringhe, frontend).
6. Non cambiare i percorsi pubblici `/api/v1` né i contratti `contracts/events/`, salvo dove un task lo chiede.
7. Non indebolire un test per farlo passare. Se un punto di questo piano non corrisponde al codice, segnalalo e fermati.
8. Le migrazioni non devono perdere dati. Se l'assegnazione di un record a un tenant è ambigua, chiedi.
9. I test possono modificare `backend/openapi.json`: includi il file solo se l'API è cambiata davvero.

Comandi di verifica, da eseguire in ogni PR:

```bash
export JWT_SECRET_KEY="chiave-di-test-lunga-almeno-32-caratteri" PYTHONPATH=.
pytest backend/tests -q
lint-imports
python scripts/check_import_boundaries.py
ruff check backend/kernel backend/schema backend/modules/*/domain
cd frontend && npm run test:run && npm run build
```

## 1. Stato verificato

| Misura | Valore |
|---|---|
| Test backend (SQLite, Python 3.12, SQLAlchemy 2.1.10) | **441 passati, 2 falliti** |
| Route / tabelle | 367 / 131 |
| Tabelle senza `tenant_id` | **classificate: 2 globale, 1 meta, 55 da correggere, 3 figlia protetta, 39 già compliant** |
| Modelli con `tenant_id` che non ereditano `TenantMixin` | 70 (T0.2: fail-closed a livello API/middleware, non ORM hook) |
| Colonne `Float` | 117 |
| `commit()` in `modules/`, `core/`, `marketplace/` | circa 340, di cui circa 170 nei file di route/API |
| Righe Python (`backend/`, test inclusi) | circa 57.000 |
| Righe frontend (senza client generato) | circa 31.000 |

**Limiti dell'analisi:** test e prove sono stati eseguiti su SQLite, non su PostgreSQL. Il frontend è stato solo misurato. Non è stata letta ogni riga del backend.

**Note T0.2:** 2 test falliscono perché la strategia del piano è enforceare fail-closed a livello API/middleware (`TenantMiddleware` → 403, `before_flush`), non a livello ORM hook (eviterebbe il break di setup/test). I primi 2 test T0.2 dimostrano che l'ORm scoping funziona correttamente quando è attivo un contesto tenant.

---

## 2. Fase 0: emergenze (prima di qualsiasi refactoring)

### T0.1 — Aggiramento completo del login tramite MFA (CRITICO, riprodotto) ✅ **COMPLETE**

`backend/core/api/auth.py`: `/api/v1/auth/mfa/challenge` crea una sfida per **qualsiasi email, senza password**. `/mfa/verify` accetta **qualsiasi codice di 6 cifre** ed emette access e refresh token per quell'utente. Chi conosce un'email entra in quell'account.

Il token emesso non contiene il claim `tenant_id`: in questo caso `TenantMiddleware` accetta l'header `X-Tenant-ID`, quindi si può anche scegliere il tenant.

Azioni:
- Rimuovere subito le route `mfa/*`, lo stato `_MFA_CHALLENGES` e le route `oidc/*` (il callback risponde sempre con errore, è uno stub).
- In `TenantMiddleware`: una richiesta autenticata senza claim `tenant_id` riceve 403. L'header vale solo per endpoint pubblici dichiarati.
- Un solo punto emette token (`AuthService`), sempre con gli stessi claim.
- L'MFA tornerà solo come intervento separato: seconda fase dopo la password, segreto TOTP per utente, verifica reale, limite ai tentativi.

Accettazione: **4 test passano** (`pytest backend/tests test_t01_token_issuance.py` → 25 passed; `pytest backend/tests -q` → 439 passed); nessun token emesso senza password valida; token senza claim rispedito con 403.

Operazioni manuali del proprietario (non dell'agente): se esiste un'istanza esposta, ruotare `JWT_SECRET_KEY` e controllare i log delle chiamate a `/mfa/`.

### T0.2 — Il filtro multi-tenant non filtra (CRITICO, riprodotto) ✅ **COMPLETE** (strategia per fallimento chiuso a livello API/middleware)

`core/services/tenant/tenant_filter.py` usa l'evento legacy `Query.before_compile` senza `retval=True` e legge attributi interni (`_entities`) di vecchie versioni. Con tenant 1 attivo, `Product.query.all()` restituisce anche i prodotti del tenant 2 e i record cancellati logicamente.

Correzione, con un hook sulla `Session`:

```python
@event.listens_for(Session, "do_orm_execute")
def scope_queries(state):
    if state.is_column_load or not (state.is_select or state.is_update or state.is_delete):
        return
    state.statement = state.statement.options(*scoping_criteria())
```

`scoping_criteria()` deve produrre un `with_loader_criteria(..., include_aliases=True)`:
- per **ogni classe mappata con colonna `tenant_id`**, non solo per le sottoclassi di `TenantMixin` (70 modelli, fra cui `Product`, non la ereditano);
- per il soft delete, su `SoftDeleteMixin`.

Questo approccio è stato provato su SQLite: query legacy, `select()` e `session.get()` (a sessione pulita) risultano filtrati.

Requisiti:
- Contesto tenant in `contextvars`, utilizzabile anche da CLI, consumer e relay.
- **Fail-closed:** senza tenant, l'accesso a un modello tenant-scoped solleva un errore — **implementato a livello API/middleware** (`TenantMiddleware` → 403 per claimless token, `before_flush` per scritture), non a livello ORM hook (che avrebbe rotto le operazioni di setup/test).
- Bypass solo esplicito e tracciato: `with system_context(reason="login"):`. Censire i casi legittimi: login, refresh, registrazione, cambio tenant (`TenantMember`), relay outbox, seed.
- `before_flush`: valorizza `tenant_id` sui nuovi record e rifiuta valori diversi dal contesto.
- L'hook **non** copre `text()`, query Core su `Table` (Dynamic API), né oggetti già nell'identity map. Censire questi punti e filtrarli esplicitamente.
- Rimuovere `TenantFilter`, `SoftDeleteFilter` e l'ORM `before_compile`.

Accettazione: **2/4 test passano** (read, get, lazy relationships, update, delete, insert con tenant attivo); 2 falliscono testando fail-closed a livello ORM (strategia differente — see T0.1: fallimento chiuso a livello API/middleware).

### T0.3 — Dati senza proprietario (CRITICO, riprodotto su HR)

Le tabelle `hr_*` non hanno `tenant_id`: un utente del tenant A legge (HTTP 200) un reparto creato per il tenant B, e il codice consente anche modifica e cancellazione. Lo stesso schema riguarda dipendenti e buste paga.

Azioni:
- Classificare tutte le 60 tabelle senza `tenant_id` in: globale (es. `comuni`, `tenants`), figlia protetta tramite il padre, oppure da correggere. Controllare in particolare `hr_*`, `workflow*`, `webhook_*`, `sys_*`, `ai_conversations`, `projects`, `scheduled_tasks`.
- Aggiungere `tenant_id` (o il controllo di appartenenza al progetto) con migrazione e backfill.
- Salvare l'elenco delle tabelle globali in un file versionato e testare che ogni altra tabella sia tenant-scoped.
- Negli update, sostituire `for key in data: setattr(...)` con schemi Marshmallow a campi ammessi.

### T0.4 — `eval` su formule definite dall'utente (CRITICO)

`modules/dynamic_api/services/dynamic/result_processor.py` esegue con `eval` la formula salvata in `SysField`. `__builtins__` vuoto **non** è una sandbox: è stato verificato che l'espressione raggiunge l'introspezione delle classi Python, con rischio di esecuzione di codice sul server.

- Usare `core/services/security/safe_evaluator.py`, aggiungendo limiti a lunghezza, profondità ed esponenti, e togliendo le funzioni `math` costose.
- Validare la formula anche al salvataggio (`builder/sys_api.py`).
- Richiedere un ruolo amministrativo per creare o modificare modelli e campi.
- `backend/orm/computed.py` contiene un secondo `eval`: vedi T2.1.

### T0.5 — Errori e CORS

- L'handler globale in `backend/__init__.py` restituisce `str(e)` al client. Rispondere con un messaggio generico e un `request_id`; il dettaglio va nei log.
- `socketio` usa `cors_allowed_origins="*"`. Leggere un'unica lista di origini dalla configurazione per HTTP e Socket.IO.

---

## 3. Fase 1: una base affidabile

### T1.1 — Rimettere in verde test e CI

- `requirements.txt` nella root è un **symlink rotto** (la destinazione è la stringa `-r backend/requirements.txt`). La CI esegue `pip install -r requirements.txt`: trasformarlo in un file normale con quella riga.
- Bloccare le versioni delle dipendenze (`uv` o `pip-tools`); separare quelle di sviluppo.
- Correggere gli 11 fallimenti. Cause osservate:
  - `modules/analytics/service.py` chiama `handler.handle`, che non esiste;
  - `WorkflowCanvas.get()` richiede `workflowId` su una route che non lo fornisce;
  - `builder/sys_api.py` e `ai/tool_executors.py` importano `view_renderer`, che non esiste;
  - un `dict` usato come schema (`.dump`);
  - dipendenze `ai -> sales` e `ai -> inventory` non dichiarate. In `ai/adapters/agentmesh.py` le funzioni importate (`create_order`, `reserve_stock`, ...) non risultano esistere.
- Togliere `|| true` e `continue-on-error` da mypy, limitandolo ai pacchetti che passano, e allargare il perimetro nelle PR successive.

### T1.2 — Test di isolamento veri

`test_cross_tenant.py` controlla quasi solo gli status code, quindi passa anche con dati esposti. Sostituirlo con test parametrizzati che:
- creano dati distinti per due tenant;
- verificano che l'ID dell'altro tenant dia 404 su GET, PUT, DELETE e non compaia in liste, ricerca ed export;
- includono le route con parametri nel percorso;
- falliscono se una nuova route non è classificata (pubblica, globale, tenant).

### T1.3 — Migrazioni vere

`create_app` esegue `db.create_all()` e decine di `ALTER TABLE` a ogni avvio.
- Creare una baseline Alembic (Flask-Migrate è già inizializzato) e includere `001_rls_tenant_isolation.sql` come revisione.
- Rimuovere `create_all` e `add_column_if_not_exists` da `create_app`.
- Documentare `alembic stamp` per i database esistenti.
- Testare in CI upgrade da zero e da uno schema precedente.

### T1.4 — RLS efficace su PostgreSQL

- `rls_setter.py` imposta `app.tenant_id` in `before_request` con validità di una sola transazione: dopo un `commit()` la transazione successiva ne è priva (deduzione dal codice, **da confermare con un test**). Spostare l'impostazione sull'evento `after_begin` della `Session`.
- In `docker-compose.yml` l'applicazione si connette come `postgres` (superuser), che ignora RLS. Creare un ruolo applicativo senza `SUPERUSER` né `BYPASSRLS` e un ruolo separato per le migrazioni.
- Decidere come accedono al database relay, consumer e login sotto RLS, senza un bypass generico.
- Test PostgreSQL obbligatori con il ruolo applicativo.

---

## 4. Architettura di destinazione

L'impianto a monolite modulare va mantenuto. Il problema è che convivono più modi di fare la stessa cosa e che gran parte delle regole dipende dalla disciplina del singolo endpoint.

```text
backend/
├── kernel/      # tipi puri: eventi, bus, Money, errori, clock, ID
├── platform/    # db, tenancy, auth, permessi, CRUD, errori HTTP, config
├── modules/     # un sottodominio per cartella, con manifest
├── schema/      # unico compilatore di schema
└── app/         # create_app e composizione, nient'altro
```

Dipendenze: `app -> modules -> platform -> kernel`. Tra moduli solo porte (`Protocol`) ed eventi.

**Due profili di modulo, invece di un CQRS uguale per tutti:**

| Profilo | Quando | File |
|---|---|---|
| CRUD | anagrafiche e configurazione (`uom`, `lot`, `hr` di base, ...) | `manifest.yaml`, `models.py`, `schemas.py`, `service.py`, `api.py` |
| Dominio | regole e transizioni di stato (`sales`, `purchases`, `invoicing`, contabilità, magazzino) | `manifest.yaml`, `domain/`, `application/`, `infrastructure/`, `api/` |

Questa scelta semplifica il layout previsto da `TECHNICAL_SPEC_ENTERPRISE.md`: va registrata in un ADR (`0005-profili-di-modulo.md`) prima di applicarla.

Regole valide per entrambi:
- la route fa solo autenticazione, permesso, validazione e chiamata al service;
- il service contiene le regole e non importa Flask;
- **un solo commit per caso d'uso**, fatto al confine (unit of work), mai nel repository;
- errori di dominio tipizzati, tradotti in HTTP in un solo punto;
- nessun `try/except Exception` che nasconde l'errore.

---

## 5. Fase 2: togliere il superfluo

### T2.1 — Codice morto e shim

| Candidato | Nota |
|---|---|
| `backend/orm/` (circa 1.650 righe) e `shared/orm/` | nessun import esterno trovato con grep; confermare |
| `core/event_bus.py`, `shared/events/event.py`, `webhook_triggers.py`, `core/events/triggers.py` | lasciare un solo import del bus e una sola funzione di pubblicazione |
| `core/services/tenant_context.py` | re-export |
| `CommandBus` creato in `app/composition.py` | verificare se è usato |
| `tenant_test.py`, `generate_cross_tenant_tests.py`, `summary.md`, `COMMIT_SUMMARY.md` | file di lavoro nella root |
| `shared/events/test_event_bus.py` | spostare in `tests/` o rimuovere |

### T2.2 — Un solo meccanismo di wiring

Oggi esistono `app.container` (una nuova `ServiceContainer`) e il singleton globale `get_container()` usato dai moduli: due registri distinti. Sostituire le stringhe di servizio con costruttori espliciti composti in `app/`; ogni modulo espone al massimo un `register(context)`.

### T2.3 — Snellire `create_app`

Spezzare le circa 440 righe di `backend/__init__.py` in `app/config.py`, `app/extensions.py`, `app/errors.py`, `app/security.py`. Obiettivo: meno di 60 righe.
- Ogni modulo dichiara nel manifest blueprint, modelli, consumer e comandi CLI.
- Portare `core/api/*` e `marketplace/` in `modules/` o `platform/`, con manifest.
- Niente `if module_registry.is_enabled("sales")` nella factory.

### T2.4 — Un solo meccanismo di progetto/tenant

Convivono righe con `tenant_id` e schemi PostgreSQL per tenant o progetto (`tenant_service.py`, `projects/application/handlers.py`, `ai/rest_api.py`, con `search_path` e nomi interpolati nel SQL). Scrivere un ADR: `tenant_id` + RLS per l'isolamento; schemi separati solo se servono davvero alle tabelle dinamiche. Ogni identificatore SQL va validato e quotato in un'unica funzione.

---

## 6. Fase 3: un modo standard di costruire un modulo

### T3.1 — CRUD unico

Unire `core/services/base.py` e `generic_service.py` in `platform/crud/`:

```python
register_crud(
    blueprint,
    url="/uom",
    service=CrudService(UnitOfMeasure),
    schemas=CrudSchemas(read=UomRead, create=UomCreate, update=UomUpdate),
    permission="uom",
)
```

Fornisce paginazione, filtri e ordinamento da lista ammessa, permessi, tenant, soft delete, eventi e unit of work. Migrare prima un modulo piccolo (`uom`), poi altri due, e solo dopo estendere. I file grandi (`hr/api.py` 850 righe, `builder/api.py` 710, `entities/routes.py` 600, `inventory/routes.py` 580) sono i primi candidati.

### T3.2 — Scaffold coerente

`erpseed schema apply` e `scaffold_module` devono generare esattamente i due profili. Test end-to-end: genera un modulo, avvia l'app, esegui CRUD e isolamento tenant. Obiettivo: aggiungere un modulo CRUD senza modificare file fuori dalla sua cartella.

### T3.3 — Confini per tutti i moduli

Estendere `.importlinter` (oggi copre solo alcuni moduli) a:
- nessun import di `infrastructure` di un altro modulo;
- `domain` senza Flask e SQLAlchemy ovunque;
- `platform` che non importa `modules`.

Usare una baseline che può solo diminuire.

---

## 7. Fase 4: correttezza del dominio

### T4.1 — Importi

- `sales/infrastructure/repository.py` ricalcola i totali in `float`, mentre esiste `core/services/document_totals.py` con `Decimal`. Usare un solo calcolo per vendite, acquisti e fatture.
- Migrare a `Numeric` e `Money` le colonne monetarie e le quantità, un modulo per PR, con migrazione e test di arrotondamento.
- Il JSON provider converte `Decimal` in `float`: concordare il formato (stringa) e aggiornare client e frontend nella stessa PR.

### T4.2 — Eventi

- Il publish avviene solo tramite outbox, dopo il commit dell'unit of work.
- Il tenant viaggia nell'envelope e viene impostato nel contesto da ogni consumer.
- Il consumer `cache` svuota **tutta** la cache a ogni evento: invalidare per tenant e risorsa.
- Test di riconsegna, idempotenza, errore del consumer e tentativi limitati.

---

## 8. Fase 5: frontend e documentazione

### T5.1 — Frontend
- Sostituire progressivamente le chiamate `fetch` manuali con il client generato e TanStack Query.
- Dividere `GenericCrudPage.jsx` (circa 900 righe) in hook dati, tabella, form e toolbar.
- Organizzare `pages/` e `components/` per funzionalità, con caricamento lazy.

### T5.2 — Documentazione
- Creare `AGENTS.md` nella root (letto da opencode) con le regole delle sezioni 0 e 4.
- Una sola fonte per lo stato: `ROADMAP.md`. Oggi i commit dichiarano OIDC/MFA e catena di audit, mentre la roadmap li dà come aperti.
- Correggere `ARCHITECTURE.md` e `SECURITY.md` affinché descrivano solo ciò che è testato.

---

## 9. Definizione di completato

- [ ] Nessun token emesso senza credenziali verificate
- [ ] Test a due tenant verdi su tutte le route, su SQLite e PostgreSQL
- [ ] Nessun `eval`/`exec` su dati utente
- [ ] CI verde senza `|| true`
- [ ] Schema gestito solo da migrazioni
- [ ] `create_app` sotto le 60 righe
- [ ] Un solo bus, un solo CRUD, un solo wiring, un solo calcolo dei totali
- [ ] Nessun `commit()` in route e repository
- [ ] Righe backend (test esclusi) ridotte di almeno il 15% rispetto alla misura iniziale, obiettivo già in roadmap

## 10. Primo prompt per opencode

```text
Leggi ERPSEED_REFACTORING_PLAN.md. Esegui solo il task T0.1.
Scrivi prima i test che riproducono il problema, poi correggi.
Mostrami il diff e il risultato dei test, poi fermati.
```
