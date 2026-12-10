"""Contract tests for the canonical Fase 7.4 schema compiler."""

import json
from pathlib import Path

import pytest
import yaml

from backend.core.scaffold.generator import CodeGenerator as CoreCodeGenerator
from backend.modules.builder.generator import CodeGenerator as BuilderCodeGenerator
from backend.schema import (
    CodeGenerator,
    SchemaField,
    SchemaSpec,
    apply_schema,
    compile_schema,
)


def example_spec(mode: str = "build-time") -> SchemaSpec:
    return SchemaSpec(
        module="inventory",
        entity="StockCount",
        fields=(
            SchemaField(name="product_id", type="integer", required=True, title="Product"),
            SchemaField(name="quantity", type="decimal", required=True),
            SchemaField(name="notes", type="text"),
            SchemaField(name="tenant_fields", type="json", custom_per_tenant=True),
        ),
        metadata={"label": "Conteggio magazzino"},
        custom_per_tenant=True,
        mode=mode,
    )


def test_compile_schema_is_pure_and_emits_every_artifact():
    artifacts = compile_schema(example_spec(), mode="build-time")

    # backend scaffold
    assert {"models.py", "schemas.py", "commands.py", "handlers.py", "rest_api.py"} <= set(artifacts.backend)
    # frontend scaffold
    assert {"StockCountListPage.jsx", "StockCountFormPage.jsx", "api.js"} <= set(artifacts.frontend)
    # migration
    assert "CREATE TABLE IF NOT EXISTS" in artifacts.migration
    assert '"stock_count"' in artifacts.migration
    assert '"product_id" INTEGER NOT NULL' in artifacts.migration
    assert '"quantity" NUMERIC(19,4) NOT NULL' in artifacts.migration
    assert "custom_fields JSONB" in artifacts.migration
    assert "USING GIN (custom_fields jsonb_path_ops)" in artifacts.migration
    # JSON Schema
    assert artifacts.json_schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert artifacts.json_schema["properties"]["product_id"]["type"] == "integer"
    assert "product_id" in artifacts.json_schema["required"]
    assert artifacts.json_schema["x-custom-per-tenant"] == "jsonb_indexed_or_typed_extension"
    # TypeScript client
    assert "export interface StockCount" in artifacts.typescript
    assert "export const StockCountApi" in artifacts.typescript
    assert "product_id: number;" in artifacts.typescript
    # schema-driven UI
    assert "GenericCrudPage" in artifacts.ui
    assert 'apiPath="/projects/1/data/stock_count"' in artifacts.ui
    assert 'schemaDriven' in artifacts.ui
    # runtime registration
    assert artifacts.runtime_registration["table_name"] == "stock_count"
    assert artifacts.runtime_registration["mode"] == "build-time"


def test_modes_build_time_and_runtime_share_the_same_compiler():
    build = compile_schema(example_spec("build-time"), mode="build-time")
    runtime = compile_schema(example_spec("runtime"), mode="runtime")

    assert build.backend == runtime.backend
    assert build.frontend == runtime.frontend
    assert build.migration == runtime.migration
    assert build.json_schema == runtime.json_schema
    assert runtime.runtime_registration["mode"] == "runtime"


def test_unknown_mode_field_type_and_invalid_names_are_rejected():
    with pytest.raises(ValueError, match="mode"):
        compile_schema(example_spec(), mode="wrong")

    with pytest.raises(ValueError, match="Unsupported field type"):
        SchemaField(name="x", type="spreadsheet")

    with pytest.raises(ValueError, match="Invalid field name"):
        SchemaField(name="1-bad", type="string")

    with pytest.raises(ValueError, match="Invalid entity name"):
        SchemaSpec(module="x", entity="1Bad")


def test_schema_from_yaml_and_dynamic_field_naming(tmp_path: Path):
    source = tmp_path / "stock_count.yaml"
    source.write_text(
        yaml.safe_dump(
            {
                "module": "inventory",
                "entity": "StockCount",
                "metadata": {"label": "Stock count"},
                "fields": [
                    {"name": "product_id", "type": "integer", "required": True},
                    {"name": "quantity", "type": "decimal", "constraints": ["required"]},
                ],
                "custom_per_tenant": True,
            }
        ),
        encoding="utf-8",
    )

    spec = SchemaSpec.from_yaml_file(source, mode="runtime")
    artifacts = compile_schema(spec, mode="runtime")

    assert spec.actual_table_name == "stock_count"
    assert artifacts.json_schema["properties"]["quantity"]["type"] == "number"
    assert "quantity" in artifacts.json_schema["required"]


def test_write_artifacts_build_time_output(tmp_path: Path):
    spec = example_spec()
    artifacts = compile_schema(spec)
    from backend.schema import write_artifacts

    written = write_artifacts(artifacts, tmp_path, spec)

    assert written
    assert (tmp_path / "migrations" / "001_create_stock_count.sql").exists()
    assert (tmp_path / "contracts" / "stock_count.schema.json").exists()
    assert (tmp_path / "frontend" / "StockCount" / "StockCount.tsx").exists()
    assert (tmp_path / "frontend" / "StockCount" / "api.ts").exists()
    assert (tmp_path / "backend" / "stock_count" / "models.py").exists()
    assert (tmp_path / "source.schema.json").exists()
    runtime = json.loads((tmp_path / "runtime" / "stock_count.runtime.json").read_text(encoding="utf-8"))
    assert runtime["entity"] == "StockCount"


def test_apply_schema_build_time_and_runtime_artifacts(tmp_path: Path):
    result = apply_schema(example_spec(), output_dir=tmp_path, mode="build-time")
    assert result["written"]
    assert result["artifacts"].json_schema["title"] == "Conteggio magazzino"

    runtime = apply_schema(
        example_spec("runtime"),
        output_dir=tmp_path / "runtime",
        mode="runtime",
        app=None,
        register_runtime=False,
    )
    assert runtime["artifacts"].runtime_registration["mode"] == "runtime"


def test_cli_apply(tmp_path: Path, capsys):
    from backend.schema.cli import main as schema_main

    source = tmp_path / "schema.yaml"
    source.write_text(
        yaml.safe_dump(
            {
                "module": "inventory",
                "entity": "StockCount",
                "fields": [{"name": "quantity", "type": "integer", "required": True}],
            }
        ),
        encoding="utf-8",
    )
    output = tmp_path / "out"

    assert schema_main(["apply", str(source), "--mode", "build-time", "--output-dir", str(output)]) == 0
    printed = capsys.readouterr().out
    payload = json.loads(printed)
    assert payload["table_name"] == "stock_count"
    assert (output / "contracts" / "stock_count.schema.json").exists()


def test_legacy_scaffold_and_builder_and_dynamic_api_share_canonical_pieces():
    assert CodeGenerator is CoreCodeGenerator
    # BuilderCodeGenerator is a backwards-compatible adapter, not a second renderer.
    builder = BuilderCodeGenerator()
    assert isinstance(builder._core_gen, CodeGenerator)

    from backend.schema import generate_schema_diff_sql

    assert callable(generate_schema_diff_sql)


def test_apply_runtime_registers_model_and_fields(app, monkeypatch):
    from backend.extensions import db
    from backend.modules.builder.infrastructure.models import SysModel
    from backend.modules.builder.service import get_builder_service
    from backend.schema.apply import apply_runtime

    service = get_builder_service()
    monkeypatch.setattr(service, "sync_schema", lambda model_id, engine: ([], "test sync"))

    spec = SchemaSpec(
        module="inventory",
        entity="StockCount",
        table_name="stock_count",
        fields=(SchemaField(name="quantity", type="integer", required=True),),
        mode="runtime",
    )
    result = apply_runtime(spec, app=app, project_id=1)

    assert result["created"] is True
    assert result["added_fields"] == ["quantity"]
    with app.app_context():
        model = SysModel.query.filter_by(projectId=1, name="stock_count").one()
        field = next(item for item in model.fields if item.name == "quantity")
        assert field.type == "integer"
        assert field.required is True
        db.session.rollback()
