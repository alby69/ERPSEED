"""Canonical declarative schema model for build-time and runtime artifacts."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

NAME_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")
MODULE_RE = re.compile(r"^[a-z][a-z0-9_]*$")
TABLE_RE = re.compile(r"^[a-z][a-z0-9_]*$")

BUILTIN_FIELD_TYPES = {
    "string",
    "integer",
    "float",
    "decimal",
    "boolean",
    "date",
    "datetime",
    "text",
    "json",
    "select",
    "multiSelect",
    "multi_select",
    "relation",
    "file",
    "image",
    "currency",
    "lookup",
    "summary",
    "computed",
}


def snake_case(name: str) -> str:
    value = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", value).lower()


def class_name(name: str) -> str:
    return "".join(part.capitalize() for part in name.strip().split("_") if part)


@dataclass(frozen=True)
class SchemaField:
    name: str
    type: str = "string"
    required: bool = False
    unique: bool = False
    title: str | None = None
    default: Any = None
    options: list[Any] = field(default_factory=list)
    ui: dict[str, Any] = field(default_factory=dict)
    custom_per_tenant: bool = False

    def __post_init__(self) -> None:
        if not self.name or not NAME_RE.fullmatch(self.name):
            raise ValueError(f"Invalid field name: {self.name!r}")
        if self.type not in BUILTIN_FIELD_TYPES:
            raise ValueError(f"Unsupported field type {self.type!r} for {self.name!r}")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SchemaField:
        name = data.get("name") or data.get("technical_name") or data.get("field_name")
        if not name:
            raise ValueError("Field is missing 'name'")
        constraints = data.get("constraints", [])
        if not isinstance(constraints, list):
            constraints = []
        return cls(
            name=str(name),
            type=str(data.get("type") or data.get("field_type") or data.get("kind") or "string"),
            required=bool(data.get("required", "required" in constraints)),
            unique=bool(data.get("unique", data.get("is_unique", "unique" in constraints))),
            title=data.get("title") or data.get("label") or data.get("ui", {}).get("label"),
            default=data.get("default", data.get("default_value")),
            options=list(data.get("options") or []),
            ui=dict(data.get("ui") or {}),
            custom_per_tenant=bool(data.get("custom_per_tenant", data.get("per_tenant", False))),
        )


@dataclass(frozen=True)
class SchemaRelation:
    name: str
    target: str
    type: str = "many_to_one"
    cascade: str | None = None
    ui: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SchemaRelation:
        return cls(
            name=str(data.get("name", "")),
            target=str(data.get("target", "")),
            type=str(data.get("type", "many_to_one")),
            cascade=data.get("cascade"),
            ui=dict(data.get("ui") or {}),
        )


@dataclass(frozen=True)
class SchemaSpec:
    module: str
    entity: str
    fields: tuple[SchemaField, ...] = ()
    relations: tuple[SchemaRelation, ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)
    permissions: dict[str, Any] = field(default_factory=dict)
    extends: str | None = None
    custom_per_tenant: bool = False
    table_name: str | None = None
    mode: str = "build-time"

    def __post_init__(self) -> None:
        if not MODULE_RE.fullmatch(self.module):
            raise ValueError(f"Invalid module name: {self.module!r}")
        if not self.entity or not NAME_RE.fullmatch(self.entity):
            raise ValueError(f"Invalid entity name: {self.entity!r}")
        if self.table_name and not TABLE_RE.fullmatch(self.table_name):
            raise ValueError(f"Invalid table name: {self.table_name!r}")
        if self.mode not in ("build-time", "runtime"):
            raise ValueError("mode must be 'build-time' or 'runtime'")

    @property
    def snake_name(self) -> str:
        return snake_case(self.entity)

    @property
    def actual_table_name(self) -> str:
        return self.table_name or self.snake_name

    @property
    def title(self) -> str:
        return str(self.metadata.get("label") or self.metadata.get("title") or self.entity)

    @property
    def generated_fields(self) -> list[dict[str, Any]]:
        return [
            {
                "name": item.name,
                "type": item.type if item.type in BUILTIN_FIELD_TYPES else "string",
                "required": item.required,
                "unique": item.unique,
                "default": item.default,
                "ui": item.ui,
                "options": item.options,
            }
            for item in self.fields
        ]

    @property
    def generated_relations(self) -> list[dict[str, Any]]:
        return [
            {
                "name": item.name,
                "target": item.target,
                "type": item.type,
                "cascade": item.cascade,
                "ui": item.ui,
            }
            for item in self.relations
        ]

    @classmethod
    def from_dict(cls, data: dict[str, Any], mode: str | None = None) -> SchemaSpec:
        if not isinstance(data, dict):
            raise ValueError("Schema root must be a mapping")
        entity = data.get("entity") or data.get("name")
        module = data.get("module") or data.get("module_name") or "dynamic"
        raw_fields = data.get("fields", []) or []
        raw_relations = data.get("relations", []) or []
        if not isinstance(raw_fields, list) or not isinstance(raw_relations, list):
            raise ValueError("'fields' and 'relations' must be lists")
        return cls(
            module=str(module),
            entity=str(entity or ""),
            fields=tuple(SchemaField.from_dict(item) for item in raw_fields),
            relations=tuple(SchemaRelation.from_dict(item) for item in raw_relations),
            metadata=dict(data.get("metadata") or {}),
            permissions=dict(data.get("permissions") or {}),
            extends=data.get("extends"),
            custom_per_tenant=bool(data.get("custom_per_tenant", data.get("custom_fields_per_tenant", False))),
            table_name=data.get("table_name"),
            mode=mode or data.get("mode", "build-time"),
        )

    @classmethod
    def from_yaml_file(cls, path: str | Path, mode: str | None = None) -> SchemaSpec:
        content = Path(path).read_text(encoding="utf-8")
        data = yaml.safe_load(content)
        return cls.from_dict(data, mode=mode)

    @classmethod
    def from_sys_model(cls, model: Any, mode: str = "runtime") -> SchemaSpec:
        fields = []
        for model_field in sorted(getattr(model, "fields", []), key=lambda item: getattr(item, "order", 0)):
            fields.append(
                SchemaField(
                    name=model_field.name,
                    type=getattr(model_field, "type", "string"),
                    required=bool(getattr(model_field, "required", False)),
                    unique=bool(getattr(model_field, "is_unique", False)),
                    title=getattr(model_field, "title", None),
                    default=getattr(model_field, "default_value", None),
                    options=list(getattr(model_field, "options", None) or []),
                )
            )
        return cls(
            module="builder",
            entity=class_name(getattr(model, "name", "DynamicEntity")),
            fields=tuple(fields),
            metadata={"label": getattr(model, "title", None) or getattr(model, "name", "Dynamic Entity")},
            table_name=getattr(model, "table_name", None),
            mode=mode,
        )
