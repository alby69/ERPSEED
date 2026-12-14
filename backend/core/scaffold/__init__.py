"""
Scaffold Engine Module for ERPSEED.
Provides Schema-as-Code domain parsing and CQRS code generation commands.
"""
from backend.core.scaffold.commands import (
    DefineRelationCommand,
    GenerateMigrationCommand,
    RegisterEntityCommand,
    ScaffoldBackendCommand,
    ScaffoldFrontendCommand,
)
from backend.core.scaffold.parser import ScaffoldParseError, TemplateParser

__all__ = [
    "RegisterEntityCommand",
    "DefineRelationCommand",
    "ScaffoldBackendCommand",
    "ScaffoldFrontendCommand",
    "GenerateMigrationCommand",
    "TemplateParser",
    "ScaffoldParseError",
]
