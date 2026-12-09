# Audit di Baseline — Fase 7.0

> Data: 9 dicembre 2026
> Ambito: audit confermativo A1–A11 richiesto dalla Roadmap Enterprise.

## Metriche misurabili

| Metrica | Baseline |
|---|---:|
| Moduli sotto `backend/modules/` | 36 |
| File in `backend/models/` | 31 |
| Plugin implementati sotto `backend/plugins/` | 3 |
| Concetti separati di estensione | 3 |
| Generatori schema/artefatti separati | 3 |
| Implementazioni `EventBus` separate | 2 |
| Dichiarazioni SQLAlchemy `db.Float` | 134 |
| Righe Python backend | 55.067 |
| File test backend `test_*.py` | 32 |
| Copertura totale backend | 49 % |
| Risultato suite backend | 168 pass / 4 fail |
| Tabelle con PostgreSQL RLS | 0 rilevate |
| Credenziali admin predefinite attive nei seed/Compose | 0 |

## Risultati A1–A11

### A1 — Duplicazione modelli

- Confermata la doppia collocazione: `backend/models/` contiene 31 file e i moduli contengono modelli di dominio propri.
- Sono presenti modelli duplicati o paralleli per vendite, acquisti, prodotti, IVA e altre aree.
- Stato: **confermato**, da migrare modulo per modulo.

### A2 — Confini tra moduli

- Il repository non contiene ancora configurazioni `import-linter`.
- I moduli importano sia modelli legacy sia moduli propri; il grafo esatto non è quindi ancora verificato da CI.
- Stato: **da imporre in 7.0.4 e poi migrare in Fase 7**.

### A3 — Codice duplicato e morto

- Nessun risultato baseline numerico da `jscpd`/`vulture` era disponibile prima dell'audit.
- La dimensione iniziale del backend Python è **55.067 righe**, escludendo `__pycache__`.
- Stato: strumenti da aggiungere alla baseline durante 7.0.4/7.6.

### A4 — Importi in `float`

- Rilevate **134 dichiarazioni `db.Float` o equivalenti** nel backend.
- Sono presenti in modelli vendita/acquisto, IVA, scadenzario, contabilità plugin, magazzino plugin e payroll.
- Stato: **confermato**, migrazione a `Decimal`/`NUMERIC` prevista dalla Fase 9.

### A5 — Risoluzione tenant

- `TenantMiddleware` accetta `X-Tenant-ID`, sottodominio e JWT.
- Nessun vincolo trovato tra tenant header/sottodominio e claim JWT.
- Nessuna definizione RLS/`FORCE ROW LEVEL SECURITY` rilevata.
- Stato: **debolezza confermata**.

### A6 — Generazione schema

- Sono presenti meccanismi separati in `dynamic_api/`, `builder/` e `scaffold`.
- Stato: **confermato**, consolidamento previsto in Fase 7.4.

### A7 — Estensioni

- Esistono `backend/modules/`, `backend/plugins/` e i concetti distinti `Module`/`Modulo`.
- `inventory` è presente sia come modulo sia come plugin.
- Stato: **confermato**, consolidamento previsto in Fase 7.2.

### A8 — Copertura

- Suite eseguita con `pytest --cov=backend`.
- Risultato: **49 % totale**, con **168 test passati e 4 test falliti**.
- I 4 fallimenti sono tutti in `test_safe_evaluator.py`: `SafeEvaluator.evaluate()` restituisce `None`.
- Stato: baseline registrata; i test specifici per modulo non sono ancora uniformi.

### A9 — Eventi e notifiche

- Esistono due implementazioni `EventBus`: `backend/shared/events/event_bus.py` e `backend/core/event_bus.py`.
- Webhook e workflow hanno percorsi separati oltre agli event bus di modulo.
- Stato: **consolidamento necessario in Fase 7.3**.

### A10 — Credenziali e segreti

- Le credenziali admin `admin@erpseed.org / admin123` sono state rimosse dai seed, da Compose e dalla documentazione operativa.
- Gitleaks locale: **nessun leak nel worktree corrente**.
- Gitleaks storico: **7 findings revisionati** e registrati in `.gitleaksignore` come baseline storica.
- Stato: nessuna nuova credenziale admin predefinita; la chiave OpenRouteService precedentemente presente deve essere considerata esposta e ruotata dal gestore.

### A11 — Baseline complessiva

| Obiettivo | Baseline |
|---|---:|
| Violazioni di confine | 114 (baseline 7.0.4) |
| Duplicazione `jscpd` | non misurata |
| Righe backend | 55.067 |
| Meccanismi estensione | 3 |
| Generatori schema | 3 |
| Bus eventi | 2 |
| Copertura totale | 49 % |
| RLS tenant | 0 % |
| Credenziali admin predefinite | 0 |
| Dichiarazioni Float | 134 |
| Test cross-tenant dichiarati | non presenti |

## Decisioni conseguenti

1. Procedere con i fitness test 7.0.4 usando una baseline che non possa crescere.
2. Mantenere il feature freeze; i successivi interventi riguardano sicurezza e architettura.
3. Non dichiarare completate Fase 6 o blocchi ERP precedenti finché i controlli di baseline non li confermano.
