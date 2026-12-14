# Developer Guide — ERPSEED

Setup iniziale: [GETTING_STARTED](GETTING_STARTED.md). Architettura: [ARCHITECTURE](ARCHITECTURE.md). Contratti API: [API](API.md).

## Regole di governo

- **Feature freeze funzionale fino al termine Fase 7.** Ammessi bugfix, sicurezza, interventi in roadmap. Ogni cambio deve lasciare la base più piccola/semplice o includere ADR con eccezione.
- **KISS / Unix / DRY:** una responsabilità per componente; un meccanismo per responsabilità; una fonte di verità. No astrazione prima del terzo uso reale.
- **Confini:** verifica `scripts/check_import_boundaries.py`; non aumentare baseline; no `backend.models`, `backend.plugins`, bus/event dispatcher paralleli.
- **Test obbligatori.** Caratterizza comportamento esistente prima di refactor; testa evento e stato atomici, rollback, idempotenza quando pertinenti.
- **OpenAPI regenerated.** I test possono aggiornare `backend/openapi.json`; ripristina se non vuoi includere cambi (`git checkout -- backend/openapi.json`).

## Git workflow

1. Aggiorna `main`; crea branch `feature/<nome>` o `fix/<nome>`.
2. Commit atomici; includi backend + frontend + docs + test richiesti nella stessa PR.
3. Push; apri PR verso `main`; CI backend + frontend + boundary + documentazione verde.
4. Non riscrivere history condivisa, force push, cancellazioni di dati senza conferma.
5. Commit per blocco completato e verificato.

## Convenzioni di refactoring

1. `BaseModel` da `backend.core.models.base`; **non** `backend.models.base`.
2. `BaseService` per CRUD semplici; non riscrivere metodi disponibili.
3. Modelli SQLAlchemy appartengono al modulo proprietario `<modulo>/infrastructure/models.py`, non a un package globale. Domain dataclasses e ORM non vanno confusi.
4. **Nessun `backend.plugins` / `backend/models`.** Estensione = **module**. Lifecycle opzionale `backend.app.plugin_registry`; discovery `backend/modules/<nome>/plugin.py`. Non introdurre `backend.plugin_system`.
5. Non importare modelli / servizi di altri moduli. Scambio sincrono = `Protocol` in `application/ports.py`, implementazione infrastructure iniettata. Scambio per scritture / reazioni = `DomainEvent`.
6. Schema dinamico = `backend.core.schemas.dynamic_schemas`, fino alla Fase 7.4 fonte schema unica.
7. i18n backend con Flask-Babel `gettext` / `_()`, frontend con `react-i18next`.
8. Tipo `Decimal`, non `float`, per importi quando pertinente; valuta esplicita; niente logica fiscale/contabile nel frontend.

## Layout modulo

```text
backend/modules/<nome>/
├── __init__.py
├── manifest.yaml
├── service_api.py
├── application/
│   ├── commands/
│   ├── queries/
│   ├── handlers.py
│   └── ports.py
├── domain/
│   ├── models.py
│   └── events.py
├── infrastructure/
│   ├── models.py
│   └── repository.py
├── api/
├── migrations/
└── plugin.py             # opzionale
```

Layout legacy `models.py`, `rest_api.py`, `commands.py`, `queries.py`, `applications/`, `adapters/` esiste; non forzare rename fuori scope. Se `manifest.yaml` assente, il modulo è legacy; non crearlo solo per uniformità.

## Creare un nuovo modulo e scaffolding

```bash
# semplice BaseService + CRUD
python -m backend.cli scaffold_module --name Vehicle --type simple

# CQRS + domain events
python -m backend.cli scaffold_module --name Vehicle --type cqrs
```

Esegui dalla radice repository con `PYTHONPATH=.`. `scaffold_module` fallisce se la cartella esiste. `cqrs` genera domain/application/infrastructure/container, **non** genera automaticamente `manifest.yaml`, migrazione o registrazione app. Registra modelli, migration e blueprint nel `manifest.yaml` del modulo (`api.blueprints`): il `CompositionRoot` li carica solo se il modulo è abilitato. Non aggiungere blueprint di modulo a `backend/__init__.py`.

### CQRS minimale

```python
# application/commands.py
from dataclasses import dataclass
from backend.shared.commands import Command

@dataclass
class CreateFeatureItemCommand(Command):
    name: str
    code: str
    # tenant_id ereditato da Command; non ridefinirlo se non necessario
```

```python
# application/handlers.py
from backend.shared.handlers import CommandResult
from backend.modules.outbox.application.service import get_outbox_service
from backend.modules.feature_item.domain.events import FeatureItemCreatedEvent

class CreateFeatureItemHandler:
    def __init__(self, repository, event_bus=None, outbox=None):
        self.repository = repository
        self.event_bus = event_bus
        self.outbox = outbox or get_outbox_service()

    def handle(self, command) -> CommandResult:
        result = self.repository.create(
            {"name": command.name, "code": command.code, "tenant_id": command.tenant_id},
            commit=False,
        )
        event = FeatureItemCreatedEvent(result["id"], result, command.tenant_id)
        self.outbox.record(event, "feature_item")
        self.repository.db.session.commit()
        self.outbox.publish_pending()
        return CommandResult.ok(result)
```

Adatta `FeatureItemCreatedEvent`, `repository.db`, `aggregate`, `result` al modulo reale. Se il repository committa internamente, aggiungi `commit=False`; altrimenti non applicare questo pattern senza controllare la transazione. Handler con `commit=False` devono `rollback()` su errore.

**Scritture senza evento non devono usare questo schema.** Le write che richiedono evento + stato usano outbox; le semplici operazioni interne restano transazioni semplici.

### Eventi

Usa `backend.kernel.DomainEvent`. Eventi modulo in `domain/events.py`. `event_type`, payload JSON-serializzabile; envelope `version`, `tenant_id`, `occurred_at`, `correlation_id`, `causation_id`, `actor`. Non passare `metadata`, non esiste.

Contratti pubblici `contracts/events/<event_type>@1.json`; breaking change `@2`, periodo di coesistenza; addizioni opzionali compatibili restano `@1`. Consumer registrati su `get_event_bus()`; consumer in `backend.modules.outbox.application.consumers`; consumer su `"*"`; `run_once("<consumer>", event, handler)`. Non chiamare `WebhookService` / `WorkflowService` in parallelo a `trigger_webhook`. `trigger_webhook` emette, non consuma.

**Producer outbox checklist:** stato + `OutboxService.record`, unico commit, relay, rollback; consumer idempotente; evento non silenziato; contract test aggiornato; `processed_event` per event id; evento senza tenant policy verificata. `flask outbox-relay` per schedulazione.

## API Flask-Smorest

```python
from flask.views import MethodView
from flask_smorest import Blueprint
from flask_jwt_extended import jwt_required

blp = Blueprint("feature_items", __name__, url_prefix="/api/v1/feature-items")

@blp.route("/")
class FeatureItemList(MethodView):
    @blp.response(200)
    @jwt_required()
    def get(self):
        return []  # sostituire con service tenant-scoped
```

Tenant: non fidarti di `X-Tenant-ID` senza validazione; Fase 8 tenant da claim JWT. Permessi server-side; schema Marshmallow; `tenant_id`; paginazione/errore standard in [API](API.md).

## Testing

```bash
# dalla radice repository
PYTHONPATH=. JWT_SECRET_KEY=test-secret-key-very-long-and-secure-enough python -m pytest backend/tests backend/shared/events -q
PYTHONPATH=. python -m pytest backend/tests/test_outbox.py backend/tests/test_event_consumers.py backend/tests/test_event_contracts.py -q
PYTHONPATH=. python -m pytest backend/tests/test_outbox_products_purchases.py -q
PYTHONPATH=. python -c "import backend; print('import ok')"
PYTHONPATH=. python scripts/check_import_boundaries.py
git diff --check
```

Test specifici: `python -m pytest backend/tests/test_sales_purchases_enhancements.py -v`. Coverage `--cov=. --cov-report=html`. Non modificare test per nascondere errori; se test errato, correggi e spiega perché.

**Windows PowerShell:** `$env:PYTHONPATH="."; $env:JWT_SECRET_KEY="..."; python -m pytest ...`.

### Struttura test

```python
import pytest
from backend import create_app
from backend.extensions import db

@pytest.fixture
def app():
    app = create_app("sqlite:///:memory:")
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()
```

## Migration database

No assumere una cartella `migrations/` globale. `create_app` crea tabelle mancanti con `db.create_all`, ma **non sostituisce migration per DB esistenti**. Verifica `Flask-Migrate` + `migrations/` prima di `flask db`. Per ogni modello nuovo/modificato verifica `create_all`, schema PostgreSQL, upgrade/downgrade, dati esistenti. Se un modulo ha `migrations/`, segui il suo pattern.

## Pattern rapidi

**Validazione Marshmallow**
```python
from marshmallow import Schema, ValidationError, fields, validates

class ProductSchema(Schema):
    price = fields.Float(required=True)

    @validates("price")
    def validate_price(self, value):
        if value < 0:
            raise ValidationError("Price must be positive")
```

**Admin check**
```python
from flask import abort
from flask_jwt_extended import get_jwt

def admin_required(view):
    def wrapped(*args, **kwargs):
        if get_jwt().get("role") != "admin":
            abort(403, message="Admin access required")
        return view(*args, **kwargs)
    return wrapped
```
Preferire permessi reali del progetto a un wrapper nuovo se equivalente.

**Query + caching**
```python
results = MyModel.query.options(db.joinedload(MyModel.related_model)).all()
cache.clear()  # o invalidazione più mirata
```

## Troubleshooting

| Problema | Soluzione |
|----------|-----------|
| `ModuleNotFoundError` | `PYTHONPATH=.`, virtualenv, `backend.*`, `cd` radice |
| `backend.models` / `backend.plugins` | migrare import al modulo proprietario / `backend.app`; non ripristinare package rimossi |
| `Database locked` | chiudere processi; PostgreSQL per concorrenza |
| `CORS error` | origine CORS + `VITE_API_URL`, non disabilitare sicurezza in produzione |
| `JWT expired` | refresh token o nuovo login; controllare segreto |
| `DomainEvent.metadata` | campo non esiste; usare envelope fields / payload |
| Evento non ricevuto | verificare outbox `published_at`, relay, `processed_event`, event type + version + contract, handler registration, rollback |
| Evento consegnato due volte | consumer idempotente + `run_once`, unicità `(event_id, consumer)`, at-least-once |

**Risorse:** [Flask](https://flask.palletsprojects.com/), [Flask-Smorest](https://flask-smorest.readthedocs.io/), [SQLAlchemy](https://docs.sqlalchemy.org/), [Marshmallow](https://marshmallow.readthedocs.io/), [Flask-JWT-Extended](https://flask-jwt-extended.readthedocs.io/).
