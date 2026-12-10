# Getting Started

Guida minima per avviare ERPSeed con Docker o in locale. Per apprendere la piattaforma vedi [USER_MANUAL](USER_MANUAL.md); per sviluppo vedi [DEVELOPER_GUIDE](DEVELOPER_GUIDE.md).

## Requisiti

**Docker:** Docker + Docker Compose.

**Locale:** Python 3.12+, Node.js 20+, Git; PostgreSQL 15+ opzionale (SQLite è il default di sviluppo).

## 1. Clona e configura

```bash
git clone https://github.com/alby69/ERPSEED.git
cd ERPSEED
cp .env.example .env
```

Compila `.env`. Obbligatori per Docker: `POSTGRES_PASSWORD`, `SECRET_KEY`, `JWT_SECRET_KEY`. Usa valori casuali e **non** inserire segreti nel repository. `OPENROUTER_API_KEY` è necessario solo per AI remota; sono supportati anche OpenAI, Anthropic e Ollama locale.

## 2. Avvio con Docker Compose

```bash
docker-compose up -d --build
# alternativa moderna: docker compose up -d --build
```

Servizi: backend `5000`, frontend `5173`, Swagger `http://localhost:5000/swagger-ui`, PostgreSQL `5432`, Redis `6380` host. I container inizializzano schema e dati iniziali; al termine crea l'amministratore:

```bash
docker-compose exec backend python -m backend.cli bootstrap
```

Segui le istruzioni per email e password. **Password:** almeno 12 caratteri, 8 caratteri diversi; non vengono create credenziali predefinite.

## 3. Setup locale senza Docker

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate       # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..
```

Crea `backend/.env` (o usa variabili d'ambiente):

```dotenv
DATABASE_URL=sqlite:///data.db
JWT_SECRET_KEY=replace-with-a-long-random-secret
SECRET_KEY=replace-with-a-random-flask-secret
FLASK_ENV=development
FLASK_DEBUG=1
PYTHONPATH=..
```

`PYTHONPATH=..` serve se avvii con `cd backend`; avviando dalla radice usa `PYTHONPATH=.`. Per PostgreSQL `DATABASE_URL=postgresql://postgres:PASSWORD@localhost:5432/erpseed`. Non eseguire `flask db migrate` / `upgrade` senza una configurazione Flask-Migrate verificata: nel repository non è definita una cartella `migrations/`. Schema base è creato da `create_app()` con `db.create_all()`; su database esistenti verifica gli aggiornamenti schema separatamente.

Avvia dalla radice, con virtualenv attivato e `PYTHONPATH=.`:

```bash
python run.py
# alternativa Flask, con FLASK_APP=backend:
# flask run --host=0.0.0.0 --port=5000
```

Seed iniziale opzionale:

```bash
PYTHONPATH=. python -m backend.seeds.seed_initial
PYTHONPATH=. python -m backend.seeds.seed_metadata
```

Bootstrap admin locale:

```bash
PYTHONPATH=. python -m backend.cli bootstrap
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Crea `frontend/.env.local` con `VITE_API_URL=http://localhost:5000`. Applicazione: `http://localhost:5173`. `VITE_API_URL`, `VITE_API_BASE_URL` e `VITE_BACKEND_URL`, quando configurate, vanno verificate per match col backend.

## Test

```bash
cd /percorso/ERPSEED
PYTHONPATH=. JWT_SECRET_KEY=test-secret-key-very-long-and-secure-enough python -m pytest backend/tests backend/shared/events
PYTHONPATH=. python scripts/check_import_boundaries.py
cd frontend && npm run test:run
```

## Configurazione utile

| Variabile | Default / scopo |
|-----------|-----------------|
| `DATABASE_URL` | `sqlite:///data.db`; stringa connessione DB |
| `JWT_SECRET_KEY` | obbligatoria, almeno 32 caratteri consigliati |
| `SECRET_KEY` | segreto Flask |
| `CACHE_TYPE` | `SimpleCache` / `NullCache` in test; `RedisCache` in produzione se configurato |
| `CACHE_REDIS_URL` / `REDIS_URL` | Redis cache/code dove supportato |
| `VITE_API_URL` | backend base URL frontend, default `http://localhost:5000` |
| `LLM_PROVIDER` | `openrouter`, `openai`, `anthropic`, `ollama` |
| `AUDIT_TENANTLESS_EVENTS` | `skip` (default) o `reject` per audit eventi senza tenant |

## Comandi Docker e Makefile

```bash
docker-compose ps
docker-compose logs -f backend
docker-compose down
docker-compose up -d
```

Se `Makefile` è presente nel proprio ambiente: `make up`, `make down`, `make build`, `make logs`, `make restart`, `make ps`, `make init`, `make db-reset`. `make db-reset` è distruttivo: verifica sempre il target e il volume coinvolto.

Container backend `docker-compose exec backend /bin/bash`; PostgreSQL `docker-compose exec db psql -U postgres -d erpseed`; Redis `docker-compose exec redis redis-cli`. La porta host Redis è `6380`, la porta interna `6379`.

## Risoluzione problemi

- **Container non parte:** `docker-compose logs backend`, poi `docker-compose down`, `docker-compose up -d --build`. `docker-compose down -v` cancella i volumi: non usarlo senza backup e conferma.
- **Database non raggiungibile:** `docker-compose ps db`; localmente verifica `DATABASE_URL`.
- **`ModuleNotFoundError`:** dalla radice usa `PYTHONPATH=.`; localmente attiva virtualenv.
- **Permessi (Linux/macOS):** correggi proprietario delle cartelle, non usare `chown` indiscriminato.
- **Database locked (SQLite):** ferma processi concorrenti o usa PostgreSQL.
- **CORS/JWT:** verifica origine frontend, token, `JWT_SECRET_KEY`, `VITE_API_URL`.

Riferimenti: [ARCHITECTURE](ARCHITECTURE.md#struttura-repository), [API](API.md).
