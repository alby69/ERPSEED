"""Compatibility shim: canonical schema renderer lives in ``backend.schema``."""

from backend.schema.code_generator import (
    MM_TYPE_MAP,
    SA_TYPE_MAP,
    CodeGenerator,
    camel_to_snake,
)

__all__ = ["CodeGenerator", "MM_TYPE_MAP", "SA_TYPE_MAP", "camel_to_snake"]
