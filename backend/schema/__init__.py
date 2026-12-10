"""Canonical schema compiler shared by scaffold, builder, dynamic API and CLI."""

from backend.schema.code_generator import CodeGenerator
from backend.core.utils.utils import generate_schema_diff_sql

from .apply import apply_schema
from .compiler import CompiledArtifacts, compile_schema, write_artifacts
from .models import SchemaField, SchemaRelation, SchemaSpec

__all__ = [
    "CodeGenerator",
    "CompiledArtifacts",
    "SchemaField",
    "SchemaRelation",
    "SchemaSpec",
    "apply_schema",
    "compile_schema",
    "generate_schema_diff_sql",
    "write_artifacts",
]
