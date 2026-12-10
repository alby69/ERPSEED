# ADR 0003 — Fonte unica dello schema

- **Stato:** accettato; Fase 7.4 implementata
- **Data:** 10 Dicembre 2026
- **Riferimenti:** SPEC-04

## Contesto

ERPSeed aveva scaffolding CLI, Schema-as-Code, Builder no-code e Dynamic API con renderer e mappe di campi duplicati. Fase 7.4 richiede `scaffold`, `builder`, `dynamic_api`, `scaffold_from_yaml`, CLI e runtime convergano in `backend/schema`, con compilatore puro `schema → artefatti`, build-time/runtime, `erpseed schema apply`, JSON Schema, TypeScript, UI, migration, custom per-tenant.

## Decisione

1. `backend.schema.SchemaSpec`, `SchemaField`, `SchemaRelation`, `SchemaSpec.from_yaml_file`, `from_dict`, `from_sys_model`.
2. `backend.schema.compile_schema(spec, mode="build-time"|"runtime")` **pura**; non legge né scrive DB; deterministica; `CompiledArtifacts`.
3. **Una implementazione renderer:** `backend.schema.code_generator.CodeGenerator`. `backend.core.scaffold.generator` è shim; `backend.modules.builder.generator.CodeGenerator` è adapter; `backend.cli.scaffold.scaffold_module`, `scaffold_from_yaml`, Builder usano il renderer comune. `backend.modules.builder.application.handlers` usa `backend.schema.generate_schema_diff_sql` per schema diff Dynamic API.
4. Artefatti per schema unico: backend model/API/schema/CQRS scaffolding; frontend; `migration.sql`; `json_schema`; `typescript`; `ui`; `source`; `runtime_registration`. Nomi output in `write_artifacts`. `render_migration`, `render_json_schema`, `render_typescript`, `render_ui`.
5. **Apply:** `apply_schema`. Build-time scrive `migrations`, `contracts`, `frontend`, `backend`, `runtime`, `source.schema.json`. Runtime aggiunge `apply_runtime`: registra `SysModel` + `SysField`, `table_name`, `technical_name`, `options`, `required`, `is_unique`, chiama `BuilderService.sync_schema`, sync Dynamic API, no rete per compilazione pura.
6. **CLI `erpseed schema apply`:** `erpseed schema apply <schema.yaml>`, root `erpseed` + `erpseed.cmd`, `--mode build-time|runtime`, `--output-dir`, `--project-id`, `--no-write`, `--no-runtime-register`. Equivalenti `python -m backend.cli schema ...`, `python erpseed schema ...`.
7. **Custom per-tenant:** `custom_per_tenant`, `custom_fields`, `tenant_id`, JSONB `custom_fields`, GIN `jsonb_path_ops`, query `@>`, `tenant_id + custom_fields`, possibilità typed extension table per domini con vincoli/schema forte; PostgreSQL runtime aggiunge `custom_fields` + GIN quando richiesto; SQLite resta per test. Campi custom per tenant non vengono aggiunti alle tabelle ERP hard-coded senza migration esplicita.
8. Campi supportati: `string`, `integer`, `float`, `decimal`, `boolean`, `date`, `datetime`, `text`, `json`, `select`, `multiSelect`, `multi_select`, `relation`, `file`, `image`, `currency`, `lookup`, `summary`, `computed`. Campi non supportati vengono rifiutati in `SchemaField`, mapping prudente per Builder legacy. `metadata`, `permissions`, `relations`, `extends`, `title`, `label`, `required`, `unique`, `default`, `options`, `ui`.

## Modalità

- **build-time:** schema `.yaml` → artefatti repository; output separato; no DB.
- **runtime:** stessi artefatti + runtime registration + `apply_runtime` se `app` e registration abilitati; `erpseed schema apply --mode runtime`. Runtime usa `DATABASE_URL`, `project_id`, app `create_app` se CLI non riceve app iniettata.

## Conseguenze

- Riduce renderer e pipeline duplicate; compatibilità shim per Fase 7 feature freeze.
- Migration emessa, non applicata silenziosamente in build-time. Runtime `sync_schema` è esplicito; backup + PostgreSQL + verifica migration per produzione.
- `render_migration` target PostgreSQL; SQLite usato per test dei contratti non per validare tutte le DDL.
- `render_ui` emette `GenericCrudPage` schema-driven; `schemaDriven` si accorge nel componente in Fase 7.5.
- `render_typescript` client standalone + `GenericCrudPage` UI output; `render_json_schema`, `contracts/events` eventi separati da schema dati.
- Custom per-tenant evolve in Fase 7.5+ per query/filter UI per tenant; nessun claim di sicurezza RLS Fase 8.
