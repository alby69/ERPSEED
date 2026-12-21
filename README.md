# ERPSeed — Low-Code ERP Platform

[![CI/CD Pipeline](https://github.com/alby69/ERPSEED/actions/workflows/ci.yml/badge.svg)](https://github.com/alby69/ERPSEED/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-orange)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

ERPSeed è una piattaforma ERP open-source e modulare. Unifica moduli contabili, vendite, acquisti, magazzino, produzione, HR, CRM e progetti con un **builder low-code**, API automatiche, workflow e assistenza AI, in un'architettura **multi-tenant** e monolitica modulare.

## Quick Start con Docker

```bash
git clone https://github.com/alby69/ERPSEED.git
cd ERPSEED
cp .env.example .env
# Imposta in .env segreti, password e chiavi reali
docker-compose up -d --build
```

Crea il primo amministratore; non esistono credenziali predefinite:

```bash
docker-compose exec backend python -m backend.cli bootstrap
```

- Backend: `http://localhost:5000`
- Swagger: `http://localhost:5000/swagger-ui`
- Frontend: `http://localhost:5173`

## SSO OIDC / Keycloak Multi-tenant Authentication
ERPSeed supports SSO OpenID Connect (OIDC) authentication via Keycloak as the Identity Provider.
Multi-tenant data isolation is achieved through:
- **JWT claims** `tenant_id` and `tenant_slug` extracted from Keycloak access tokens
- **PostgreSQL Row-Level Security (RLS)** policies filtering data per tenant using `app.tenant_id`
- **TenantMiddleware** identifying the tenant from JWT claims, header, or subdomain

### Requisiti
- Keycloak container running via docker-compose (già incluso in `docker-compose.yml`)
- Realm `erpseed` creato con client `erpseed`
- Utenti tenant-specific creati nel realm Keycloak
- Configurazione `.env` con le seguenti variabili (da impostare localmente, mai committare):
  - `OIDC_PROVIDER_URL=https://localhost:8080/realms/erpseed`
  - `OIDC_CLIENT_ID=erpseed`
  - `OIDC_CLIENT_SECRET=<leggere dal proprio .env; non committare>`
  - `OIDC_SCOPES=openid profile email`
  - `OIDC_REDIRECT_URI=http://localhost:5000/auth/callback`

### Configurazione Keycloak
Il client Keycloak `erpseed` è stato configurato con:
- **Attributi claim JWT**: `claims.token.claim.tenant_id=true` e `claims.token.claim.tenant_slug=true`
- **Redirect URIs**: `http://localhost:5000/auth/callback`, `http://localhost:5000/*`
- **Realm**: `erpseed`
- **Utenti di test**: `tenant1` e `tenant2` (da associare attributi `tenant_id` e `tenant_slug`)

### Come funziona
1. Utente accede a `/login` che reindirizza a Keycloak
2. Keycloak autentica e rilascia JWT con claims `tenant_id` e `tenant_slug`
3. Flask riceve il JWT e `TenantMiddleware` estrae le claims (Method 4)
4. `g._tenant_id` e `g._tenant_slug` vengono impostati
5. `RLS setter.py` imposta `app.tenant_id` come parametro di sessione PostgreSQL
6. Le policy RLS filtrano i dati in base a `current_setting('app.tenant_id')`

Setup locale, configurazione, test e risoluzione problemi: [GETTING_STARTED](docs/GETTING_STARTED.md). Docker Compose prevede anche `docker compose`, se disponibile.

## Funzionalità principali

| Area | In sintesi |
|------|------------|
| **Low-Code Builder** | Modelli, campi, relazioni, viste, dashboard, form e workflow; API CRUD dinamiche; wizard guidato |
| **CQRS Moduli** | Command/query, eventi di dominio, repository, porte e composition root; scaffolding `simple` e `cqrs` |
| **Sales / Purchases** | Ordini, preventivi, documenti, righe con sconti, IVA, valuta, scadenze, indirizzi, magazzino, responsabili |
| **Contabilità** | Prima nota, scadenzario, bilancio verifica, IVA, registri, Intrastat, Ri.Ba., FatturaElettronicaPA XML 1.2, bilanciamento |
| **Magazzino / Produzione** | Giacenze, movimenti, lotto/seriale, inventario, BOM, cicli, ODP, MRP |
| **Acquisti / Vendite CRM** | Richieste, RFQ, ordini, resi, contratti, lead, opportunità, pipeline |
| **HR** | Dipendenti, reparti, presenze, permessi, payroll, formazione, certificazioni |
| **Eventi** | Bus unico, consumer idempotenti, outbox transazionale, relay, webhook, workflow, audit, cache, contratti eventi versionati |
| **UX** | Command Palette `Ctrl+K`, shortcut `Ctrl+S`, `Esc`, tabelle inline, vista mobile, i18n IT/EN |
| **AI / AgentMesh** | AI assistant, generazione modelli/workflow/report, capability discovery `/api/v1/ai/capabilities`, provider esterni |
| **Estensibilità** | Moduli `backend/modules`, `plugin.py` opzionale, marketplace; nessun `backend/plugins`, nessun `backend/models` |

## Struttura

```text
ERPSEED/
├── backend/
│   ├── __init__.py      # create_app
│   ├── kernel/          # eventi, comandi, tipi e utilità nucleo
│   ├── app/             # composition root, registro moduli, plugin registry
│   ├── core/            # infrastruttura e servizi trasversali
│   ├── modules/         # moduli funzionali + infrastruttura proprietaria
│   └── seeds/           # dati iniziali
├── contracts/events/    # contratti eventi JSON versionati
├── docs/                # documentazione; inizia da docs/INDEX.md
├── frontend/            # React 19 + Vite + Ant Design
└── scripts/             # controlli e automazioni di sviluppo
```

I modelli SQLAlchemy appartengono ai moduli proprietari; **non esiste un model layer globale**. Confini tra moduli verificati da `scripts/check_import_boundaries.py`.

## Stack

| Layer | Tecnologia |
|-------|------------|
| Backend | Python 3.12 · Flask 3 · Flask-Smorest/OpenAPI 3 · Flask-SQLAlchemy · Marshmallow · Flask-JWT-Extended |
| Database | PostgreSQL 15 in produzione / test CI; SQLite per sviluppo e test locale |
| Eventi | `DomainEvent` · `EventBus` · `outbox_event` · `processed_event` · `contracts/events/` |
| Frontend | React 19 · Vite · Ant Design · `@ant-design/charts` · React Query · React Router |
| AI | OpenRouter, OpenAI, Anthropic, Ollama |
| Infrastruttura | Docker Compose · Redis cache · Gunicorn · GitHub Actions |

## Test

```bash
# Backend, dalla radice repository
PYTHONPATH=. JWT_SECRET_KEY=test-secret-key-very-long-and-secure-enough python -m pytest backend/tests backend/shared/events
python scripts/check_import_boundaries.py

# Quality gate Fase 7.6 (kernel, schema, domain)
ruff check backend/kernel backend/schema backend/modules/*/domain
mypy
vulture backend/kernel backend/schema backend/modules/*/domain
PYTHONPATH=. lint-imports

# Frontend
cd frontend
npm install
npm run test:run
```

CI esegue backend, frontend, controlli di repository e documentazione. Dettagli in [DEVELOPER_GUIDE](docs/DEVELOPER_GUIDE.md) e [FRONTEND_GUIDE](docs/FRONTEND_GUIDE.md).

## Documentazione

Ingresso unico: [docs/INDEX.md](docs/INDEX.md).

### Roadmap corrente

**Feature freeze Fase 7.** Completati: Fase 7.0 (tranne metadati GitHub esterni), 7.1, 7.3, 7.4, 7.5; **7.2 parziale** (fusione fisica `ModuleRecord` e layout uniforme aperti); **7.6 parziale** (`jscpd` **2.91 %** < 3 %, restano `ruff`/`mypy` full-repo e riduzione LOC −15 %); Fasi 8–12 pendenti.

Dettaglio sintetico in [Roadmap](docs/ROADMAP.md); specifica in [TECHNICAL_SPEC_ENTERPRISE](docs/TECHNICAL_SPEC_ENTERPRISE.md); decisioni e verifiche in [CHANGELOG](CHANGELOG.md). **39 moduli** hanno `manifest.yaml`; `ModuleRegistry` risolve grafo `text` / `mermaid` e carica solo i blueprint dei moduli abilitati. Modelli legacy `backend/models`, `backend/plugins`, `Modulo`, `ModuloAttivato` sono rimossi.

Scelte rapide:
- [Avviare](docs/GETTING_STARTED.md)
- [Architettura](docs/ARCHITECTURE.md)
- [Sviluppo backend](docs/DEVELOPER_GUIDE.md)
- [Sviluppo frontend](docs/FRONTEND_GUIDE.md)
- [Manuale utente](docs/USER_MANUAL.md)
- [API](docs/API.md)
- [AgentMesh](docs/AGENTMESH.md)
- [Changelog](CHANGELOG.md)

---

**ERPSeed: Build your ERP. Your way.**
