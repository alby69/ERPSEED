"""Pure renderers used by the canonical schema compiler."""

from __future__ import annotations

import json
from typing import Any

from .models import SchemaField, SchemaSpec

SQL_TYPE_MAP = {
    "string": "VARCHAR(255)",
    "text": "TEXT",
    "integer": "INTEGER",
    "float": "DOUBLE PRECISION",
    "decimal": "NUMERIC(19,4)",
    "currency": "NUMERIC(19,4)",
    "boolean": "BOOLEAN",
    "date": "DATE",
    "datetime": "TIMESTAMPTZ",
    "json": "JSONB",
    "select": "VARCHAR(50)",
    "multiSelect": "JSONB",
    "multi_select": "JSONB",
    "relation": "INTEGER",
    "file": "VARCHAR(500)",
    "image": "VARCHAR(500)",
    "lookup": "VARCHAR(255)",
    "summary": "VARCHAR(255)",
    "computed": "VARCHAR(255)",
}

JSON_SCHEMA_TYPE_MAP = {
    "string": "string",
    "text": "string",
    "integer": "integer",
    "float": "number",
    "decimal": "number",
    "currency": "number",
    "boolean": "boolean",
    "date": "string",
    "datetime": "string",
    "json": "object",
    "select": "string",
    "multiSelect": "array",
    "multi_select": "array",
    "relation": "integer",
    "file": "string",
    "image": "string",
    "lookup": "string",
    "summary": "string",
    "computed": "string",
}

TS_TYPE_MAP = {
    "string": "string",
    "text": "string",
    "integer": "number",
    "float": "number",
    "decimal": "number",
    "currency": "number",
    "boolean": "boolean",
    "date": "string",
    "datetime": "string",
    "json": "unknown",
    "select": "string",
    "multiSelect": "string[]",
    "multi_select": "string[]",
    "relation": "number",
    "file": "string",
    "image": "string",
    "lookup": "string",
    "summary": "string",
    "computed": "string",
}


def quote_identifier(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


def json_schema_type(field: SchemaField) -> dict[str, Any]:
    schema: dict[str, Any] = {"type": JSON_SCHEMA_TYPE_MAP.get(field.type, "string")}
    if field.type == "date":
        schema["format"] = "date"
    elif field.type == "datetime":
        schema["format"] = "date-time"
    elif field.type == "multiSelect":
        schema["items"] = {"type": "string"}
    elif field.type == "multi_select":
        schema["items"] = {"type": "string"}
    if field.options:
        if schema["type"] == "array":
            schema["items"] = {"type": "string", "enum": field.options}
        else:
            schema["enum"] = field.options
    if field.title:
        schema["title"] = field.title
    if field.default is not None:
        schema["default"] = field.default
    if field.custom_per_tenant:
        schema["x-custom-per-tenant"] = True
    return schema


def render_json_schema(spec: SchemaSpec) -> dict[str, Any]:
    properties = {field.name: json_schema_type(field) for field in spec.fields}
    schema: dict[str, Any] = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"urn:erpseed:schema:{spec.actual_table_name}@1",
        "title": spec.title,
        "type": "object",
        "properties": properties,
        "required": [field.name for field in spec.fields if field.required],
        "additionalProperties": bool(spec.custom_per_tenant or any(f.custom_per_tenant for f in spec.fields)),
        "x-erpseed-module": spec.module,
        "x-erpseed-entity": spec.entity,
        "x-erpseed-tenant-field": "tenant_id",
    }
    if spec.custom_per_tenant or any(field.custom_per_tenant for field in spec.fields):
        schema["x-custom-per-tenant"] = "jsonb_indexed_or_typed_extension"
    return schema


def _sql_default(field: SchemaField) -> str | None:
    value = field.default
    if value is None:
        return None
    if isinstance(value, str) and value.lower() == "now":
        return "CURRENT_TIMESTAMP"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    return None


def render_migration(spec: SchemaSpec) -> str:
    table = quote_identifier(spec.actual_table_name)
    lines = [
        f"CREATE TABLE IF NOT EXISTS {table} (",
        '    id BIGSERIAL PRIMARY KEY,',
        '    tenant_id INTEGER NOT NULL DEFAULT 0,',
        '    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,',
        '    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,',
    ]
    custom_per_tenant = spec.custom_per_tenant or any(field.custom_per_tenant for field in spec.fields)
    if custom_per_tenant:
        lines.append("    custom_fields JSONB NOT NULL DEFAULT '{}'::jsonb,")

    field_lines = []
    for field in spec.fields:
        column = quote_identifier(field.name)
        type_name = SQL_TYPE_MAP.get(field.type, "VARCHAR(255)")
        constraints = ["NOT NULL"] if field.required else []
        if field.unique:
            constraints.append("UNIQUE")
        default = _sql_default(field)
        if default:
            constraints.append(f"DEFAULT {default}")
        field_lines.append(f"    {column} {type_name}" + ((" " + " ".join(constraints)) if constraints else "") + ",")

    if field_lines:
        lines[-1] = lines[-1].rstrip(",") + ","
        lines.extend(field_lines)
    lines[-1] = lines[-1].rstrip(",")
    lines.append(");")
    lines.append(f"CREATE INDEX IF NOT EXISTS {quote_identifier(spec.actual_table_name + '_tenant_id_idx')} ON {table} (tenant_id);")
    if custom_per_tenant:
        lines.append(
            f"CREATE INDEX IF NOT EXISTS {quote_identifier(spec.actual_table_name + '_custom_fields_gin')} "
            f"ON {table} USING GIN (custom_fields jsonb_path_ops);"
        )
    return "\n".join(lines) + "\n"


def render_typescript(spec: SchemaSpec, client: bool = True) -> str:
    type_name = spec.entity
    fields = [f"    id?: number;", f"    tenant_id?: number;"]
    for field in spec.fields:
        optional = "" if field.required else "?"
        fields.append(f"    {field.name}{optional}: {TS_TYPE_MAP.get(field.type, 'string')};")
    if spec.custom_per_tenant or any(field.custom_per_tenant for field in spec.fields):
        fields.append("    custom_fields?: Record<string, unknown>;")
    interface = f"export interface {type_name} {{\n" + "\n".join(fields) + "\n}\n"
    if not client:
        return interface
    endpoint = "/api/v1/dynamic_api/" + spec.actual_table_name
    client_code = f"""

export type {type_name}Input = Partial<{type_name}>;

async function request<T>(url: string, init: RequestInit = {{}}): Promise<T> {{
    const response = await fetch(url, {{
        ...init,
        headers: {{ "Content-Type": "application/json", ...(init.headers ?? {{}}) }},
    }});
    if (!response.ok) throw new Error(await response.text());
    if (response.status === 204) return undefined as T;
    return response.json() as Promise<T>;
}}

export const {type_name}Api = {{
    list: () => request<{type_name}[]>("{endpoint}"),
    get: (id: number) => request<{type_name}>("{endpoint}/" + id),
    create: (data: {type_name}Input) => request<{type_name}>("{endpoint}", {{ method: "POST", body: JSON.stringify(data) }}),
    update: (id: number, data: {type_name}Input) => request<{type_name}>("{endpoint}/" + id, {{ method: "PUT", body: JSON.stringify(data) }}),
    remove: (id: number) => request<void>("{endpoint}/" + id, {{ method: "DELETE" }}),
}};
"""
    return interface + client_code


def render_ui(spec: SchemaSpec) -> str:
    title = spec.title.replace('"', "&quot;")
    endpoint = "/projects/1/data/" + spec.actual_table_name
    fields = json.dumps(
        [
            {
                "name": field.name,
                "title": field.title or field.name,
                "type": field.type,
                "required": field.required,
                **field.ui,
            }
            for field in spec.fields
        ],
        ensure_ascii=False,
        indent=4,
    )
    return f"""import GenericCrudPage from "@/components/GenericCrudPage";

const schemaFields = {fields};

const columns = schemaFields.map((field) => ({{
    accessor: field.name,
    header: field.title || field.name,
    type: field.type,
}}));

const formFields = schemaFields.map((field) => ({{
    name: field.name,
    label: field.title || field.name,
    type: field.type,
    required: field.required,
    ...field.ui,
}}));

export default function {spec.entity}ListPage() {{
    return (
        <GenericCrudPage
            pageTitle="{title}"
            apiPath="{endpoint}"
            columns={{columns}}
            formFields={{formFields}}
            schemaDriven
        />
    );
}}
"""


def render_runtime_registration(spec: SchemaSpec) -> dict[str, Any]:
    return {
        "mode": "runtime",
        "module": spec.module,
        "entity": spec.entity,
        "table_name": spec.actual_table_name,
        "fields": [
            {
                "name": field.name,
                "type": field.type,
                "title": field.title or field.name,
                "required": field.required,
                "unique": field.unique,
                "options": field.options,
                "ui": field.ui,
            }
            for field in spec.fields
        ],
        "custom_per_tenant": spec.custom_per_tenant or any(field.custom_per_tenant for field in spec.fields),
    }
