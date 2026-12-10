"""Canonical pure schema → artifacts compiler."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from backend.schema.code_generator import CodeGenerator

from .models import SchemaSpec
from .render import (
    render_json_schema,
    render_migration,
    render_runtime_registration,
    render_typescript,
    render_ui,
)

SCHEMA_MODES = ("build-time", "runtime")


@dataclass(frozen=True)
class CompiledArtifacts:
    backend: dict[str, str]
    frontend: dict[str, str]
    migration: str
    json_schema: dict[str, Any]
    typescript: str
    ui: str
    runtime_registration: dict[str, Any]
    source_schema: dict[str, Any]


def source_schema(spec: SchemaSpec) -> dict[str, Any]:
    """Return the normalized declarative input; no side effects."""
    return {
        "module": spec.module,
        "entity": spec.entity,
        "extends": spec.extends,
        "metadata": spec.metadata,
        "fields": spec.generated_fields,
        "relations": spec.generated_relations,
        "permissions": spec.permissions,
        "custom_per_tenant": spec.custom_per_tenant,
        "table_name": spec.actual_table_name,
        "mode": spec.mode,
    }


def compile_schema(spec: SchemaSpec, mode: str | None = None) -> CompiledArtifacts:
    """Compile one schema into all artifacts without reading/writing the DB.

    ``mode='build-time'`` emits repository scaffolding; ``mode='runtime'`` emits
    the same artifacts plus runtime registration. Rendering is deterministic.
    """
    selected_mode = mode or spec.mode
    if selected_mode not in SCHEMA_MODES:
        raise ValueError(f"Unknown schema mode {selected_mode!r}; choose {SCHEMA_MODES}")

    # Single shared renderer; backend + frontend scaffolding are delegated to the
    # existing core scaffold adapter instead of maintaining parallel generators.
    renderer = CodeGenerator()
    backend = renderer.generate_backend(
        module_name=spec.module,
        entity_name=spec.entity,
        fields=spec.generated_fields,
        relations=spec.generated_relations,
        metadata={"label": spec.title, **spec.metadata},
    )
    frontend = renderer.generate_frontend(
        module_name=spec.module,
        entity_name=spec.entity,
        fields=spec.generated_fields,
        relations=spec.generated_relations,
        metadata={"label": spec.title, **spec.metadata},
    )

    return CompiledArtifacts(
        backend=backend,
        frontend=frontend,
        migration=render_migration(spec),
        json_schema=render_json_schema(spec),
        typescript=render_typescript(spec),
        ui=render_ui(spec),
        runtime_registration=render_runtime_registration(spec) | {"mode": selected_mode},
        source_schema=source_schema(spec) | {"mode": selected_mode},
    )


def write_artifacts(artifacts: CompiledArtifacts, output_dir: str | Path, spec: SchemaSpec) -> list[str]:
    """Materialize compiled artifacts. Separated from pure :func:`compile_schema`."""
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []

    def put(relative: str, content: str) -> None:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        written.append(str(target))

    for name, content in artifacts.backend.items():
        put(str(Path("backend") / spec.actual_table_name / name), content)

    for name, content in artifacts.frontend.items():
        put(str(Path("frontend") / spec.entity / name), content)

    put(f"migrations/001_create_{spec.actual_table_name}.sql", artifacts.migration)
    put(f"contracts/{spec.actual_table_name}.schema.json", json.dumps(artifacts.json_schema, indent=2, ensure_ascii=False) + "\n")
    put(f"frontend/{spec.entity}/{spec.entity}.tsx", artifacts.ui)
    put(f"frontend/{spec.entity}/api.ts", artifacts.typescript)
    put(f"runtime/{spec.actual_table_name}.runtime.json", json.dumps(artifacts.runtime_registration, indent=2, ensure_ascii=False) + "\n")
    put("source.schema.json", json.dumps(artifacts.source_schema, indent=2, ensure_ascii=False) + "\n")
    return sorted(written)
