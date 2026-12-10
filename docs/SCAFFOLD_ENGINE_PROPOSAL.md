# Scaffold Engine — Fase 6 completata

> **Stato:** completato. La specifica originale è stata condensata; non contiene più istruzioni operative per un agente esterno. **Fase 7.4** valuta una fonte schema unica più ampia. **Archivio storico:** `docs/ARCHIVE/ROADMAP_Q3-Q4_2026.md`.

## Cosa esiste oggi

ERPSeed include un motore di scaffolding CQRS e schema-as-code **a livello progetto**, non un `apply` CLI enterprise definitivo.

### CLI scaffolding modulo

```bash
python -m backend.cli scaffold_module --name Vehicle --type simple
python -m backend.cli scaffold_module --name Vehicle --type cqrs
```

`simple`: BaseModel + CoreEntityMixin, Marshmallow, BaseService, route. `cqrs`: domain events, commands, queries, handlers, repository, API routes, container. Il pattern CQRS outbox descritto in [DEVELOPER_GUIDE](DEVELOPER_GUIDE.md) è stato aggiunto dalla Fase 7.3 ma non va inteso come automazione di ogni scaffold legacy senza controllo.

### Schema-as-Code `scaffold_from_yaml`

- `backend.core.scaffold.parser.TemplateParser`
- `backend.core.scaffold.generator.CodeGenerator`
- `backend.core.scaffold.commands`
- `scaffold_from_yaml(yaml_path, output_dir=...)`
- `POST /api/v1/builder/scaffold`
- Template Jinja `backend/core/scaffold/templates/backend/`, `.../frontend/`
- Test `backend/tests/test_scaffold_generator.py`, `backend/tests/test_scaffold_parser.py`

Sintassi esempio (template originale, non output shell-safe):

```yaml
module: sales
entity: SalesOrder
extends: BaseDocument
metadata:
  label: "Ordine di Vendita"
  icon: "ShoppingCartOutlined"
fields:
  - name: order_number
    type: string
    constraints: [required, unique]
    ui: { label: "Numero Ordine", width: 150 }
  - name: order_date
    type: date
    default: now
  - name: total_amount
    type: decimal
    ui: { readonly: true }
relations:
  - name: customer
    target: entities.Subject
    type: many_to_one
  - name: lines
    target: sales.SalesOrderLine
    type: one_to_many
    cascade: all
permissions:
  create: ["admin", "sales_manager"]
  read: ["admin", "sales_manager", "viewer"]
```

I nomi `entities.Subject`, `sales.SalesOrderLine`, `sales` non sono necessariamente moduli attuali: adattare a `entities.Soggetto`, `sales.SalesOrderLine`, target reali. `extends`, `ui`, `permissions`, `metadata` dipendono dalle capability reali del parser; verificare prima di produzione.

## Relazioni con Fase 7.4

**Fase 7.4 completata.** `backend.schema`, `erpseed schema apply`, `apply_schema`, `CodeGenerator` canonico, scaffold + Builder + Dynamic API adapters, runtime/build-time, migration + JSON Schema + TS + UI, custom per-tenant. Non c'è un secondo compilatore. Scaffold Fase 6 resta compatibilità. [ADR 0003](adr/0003-schema-fonte-unica.md).

Questa pagina conserva la storia Fase 6, non il piano esecutivo corrente. Verità scaffold: [DEVELOPER_GUIDE](DEVELOPER_GUIDE.md#creare-un-nuovo-modulo-e-scaffolding); roadmap Fase 7.4: [ROADMAP](ROADMAP.md#fase-7-fondamenta-di-disaccoppiamento-q1-q2-2027).

## Contratti verificati Fase 6 / 7.3

- [x] Parser DSL YAML e errori chiari
- [x] Comandi di dominio serializzabili
- [x] Backend scaffolding + template Jinja2
- [x] Frontend scaffolding + template Jinja2
- [x] CLI + API `/api/v1/builder/scaffold`
- [x] Test integrazione + contratto eventi Fase 7.3; **non** test `event_bus` legacy
- [x] Frontend `GenericCrudPage`, `InlineEditableTable`, `ProductLookupInput`, Command Palette; **totale backend Fase 7.5**, non assunto
- [x] Bus eventi Fase 7.3, **non** `backend.core.event_bus` con dispatch legacy

## Componenti `InlineEditableTable`

Path reale `frontend/src/components/core/InlineEditableTable.jsx`. Supporta righe, aggiunta/rimozione, sconti, IVA, recalcolo client storico; per totali canonici preferire backend / Fase 7.5. `ProductLookupInput` path reale `frontend/src/components/core/ProductLookupInput.jsx`, non `components/ui`.

---

> [Indice](INDEX.md) · [Roadmap Fase 7.4](ROADMAP.md) · [Cronologia](../CHANGELOG.md)
