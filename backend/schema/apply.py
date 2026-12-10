"""Apply a canonical schema in build-time or runtime mode."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .compiler import CompiledArtifacts, compile_schema, write_artifacts
from .models import SchemaSpec

RUNTIME_FIELD_TYPES = {
    "string",
    "integer",
    "float",
    "boolean",
    "date",
    "datetime",
    "text",
    "select",
    "multiSelect",
    "relation",
    "file",
    "image",
    "json",
    "currency",
    "lookup",
    "summary",
    "computed",
}


def apply_schema(
    spec: SchemaSpec,
    output_dir: str | Path | None = None,
    mode: str = "build-time",
    project_id: int = 1,
    app=None,
    register_runtime: bool = True,
    write_output: bool = True,
) -> dict[str, Any]:
    """Compile and materialize a schema.

    Build-time mode writes artifacts. Runtime mode compiles the same artifacts
    and, when ``app`` is supplied + ``register_runtime``, registers a dynamic
    model in Builder + synchronizes its table through Dynamic API schema diff.
    """
    runtime_spec = SchemaSpec(**{**spec.__dict__, "mode": mode})
    artifacts: CompiledArtifacts = compile_schema(runtime_spec, mode=mode)
    output = Path(output_dir or (Path("generated") / spec.actual_table_name))

    result: dict[str, Any] = {
        "mode": mode,
        "entity": spec.entity,
        "module": spec.module,
        "table_name": spec.actual_table_name,
        "artifacts": artifacts,
    }

    if write_output:
        result["written"] = write_artifacts(artifacts, output, spec)
    if mode == "runtime" and app is not None and register_runtime:
        result["runtime"] = apply_runtime(runtime_spec, app=app, project_id=project_id)
    return result


def apply_runtime(spec: SchemaSpec, app, project_id: int = 1) -> dict[str, Any]:
    """Register/sync a runtime model using Builder + Dynamic API underneath."""
    if app is None:
        raise ValueError("Runtime registration requires a Flask app")

    with app.app_context():
        from backend.extensions import db
        from backend.modules.builder.infrastructure.models import SysModel
        from backend.modules.builder.service import get_builder_service

        service = get_builder_service()
        table_name = spec.actual_table_name
        model_name = spec.snake_name

        model = SysModel.query.filter_by(projectId=project_id, name=model_name).first()
        created = False
        if model is None:
            model = service.create_model(
                projectId=project_id,
                name=model_name,
                title=spec.title,
                description=spec.metadata.get("description"),
                technical_name=table_name,
                table_name=table_name,
            )
            created = True

        existing_fields = {field.name for field in getattr(model, "fields", [])}
        added_fields = []
        for field in spec.fields:
            if field.name in existing_fields:
                continue
            field_type = field.type if field.type in RUNTIME_FIELD_TYPES else "string"
            service.create_field(
                modelId=model.id,
                name=field.name,
                field_type=field_type,
                title=field.title or field.name,
                required=field.required,
                is_unique=field.unique,
                options=json.dumps(field.options) if field.options else None,
            )
            added_fields.append(field.name)

        db.session.refresh(model)
        sql_commands, message = service.sync_schema(model.id, db.engine)

        # Runtime custom fields use a JSONB extension column on tenant-scoped
        # tables when requested, keeping schemas per tenant without changing
        # hard-coded ERP tables. SQLite tests verify artifacts; PostgreSQL runs
        # JSONB + GIN in production.
        custom_per_tenant = spec.custom_per_tenant or any(field.custom_per_tenant for field in spec.fields)
        if custom_per_tenant and db.engine.dialect.name == "postgresql":
            from sqlalchemy import inspect, text

            schema_name = f"project_{project_id}"
            inspector = inspect(db.engine)
            existing_columns = {column["name"] for column in inspector.get_columns(table_name, schema=schema_name)}
            if "custom_fields" not in existing_columns:
                db.session.execute(
                    text(f'ALTER TABLE "{schema_name}"."{table_name}" ADD COLUMN custom_fields JSONB NOT NULL DEFAULT \'{{}}\'::jsonb')
                )
            db.session.execute(
                text(
                    f'CREATE INDEX IF NOT EXISTS "{table_name}_custom_fields_gin" '
                    f'ON "{schema_name}"."{table_name}" USING GIN (custom_fields jsonb_path_ops)'
                )
            )
            db.session.commit()

        return {
            "created": created,
            "model_id": model.id,
            "added_fields": added_fields,
            "sql_commands": sql_commands,
            "message": message,
            "custom_per_tenant": custom_per_tenant,
        }
