# mypy: disable-error-code="valid-type"
"""
Computed Fields Engine - Handles calculation of computed fields.

Evaluates Python expressions for computed fields based on other field values.

Uses SafeEvaluator instead of eval() to prevent code execution
vulnerabilities from user-defined computed scripts.

Acceptance criteria:
- No code execution via eval/exec
- Only predefined mathematical, logical, and utility functions allowed
- Formula validation at save time
- Admin-only access to create/modify computed scripts
"""
import json
import logging
from typing import Any

from backend.core.services.security.safe_evaluator import SafeEvaluator

logger = logging.getLogger(__name__)

# Global engine instance
_computed_engine = None


def get_computed_engine() -> "ComputedFieldEngine":
    """Get the global computed field engine."""
    global _computed_engine
    if _computed_engine is None:
        _computed_engine = ComputedFieldEngine()
    return _computed_engine


class ComputedFieldEngine:
    """Engine for computing field values dynamically.

    Replaces unsafe eval() with SafeEvaluator for safe expression
    evaluation of computed fields.
    """

    def __init__(self):
        self._functions = {}
        self._register_builtin_functions()

    def _register_builtin_functions(self):
        """Register built-in functions available in computed fields."""
        self._functions = {
            # String functions
            "UPPER": str.upper,
            "LOWER": str.lower,
            "TITLE": str.title,
            "STRIP": str.strip,
            "LEN": len,
            # Math functions
            "SUM": sum,
            "MIN": min,
            "MAX": max,
            "ABS": abs,
            "ROUND": round,
            # Date functions
            "NOW": lambda: __import__("datetime").datetime.now(),
            "TODAY": lambda: __import__("datetime").date.today(),
            # Conversion
            "FLOAT": float,
            "INT": int,
            "STR": str,
            "BOOL": bool,
            # JSON
            "JSON_LOADS": json.loads,
            "JSON_DUMPS": json.dumps,
            # Conditional
            "IF": lambda cond, true_val, false_val: true_val if cond else false_val,
            "COALESCE": lambda *args: next((a for a in args if a is not None), None),
            # List operations
            "LIST": list,
            "JOIN": lambda lst, sep: sep.join(lst) if lst else "",
            "SPLIT": lambda s, sep: s.split(sep) if s else [],
            "MAP": lambda lst, fn: list(map(fn, lst)),
            "FILTER": lambda lst, fn: list(filter(fn, lst)),
        }

    def register_function(self, name: str, func: callable):
        """Register a custom function for use in computed fields."""
        self._functions[name.upper()] = func

    def compute(self, record: dict, field_def: dict) -> Any:
        """Compute the value of a computed field.

        Args:
            record: Dictionary of field values
            field_def: Field definition containing compute_script

        Returns:
            Computed value
        """
        compute_script = field_def.get("compute_script")
        if not compute_script:
            return None

        try:
            # Create evaluation context using SafeEvaluator
            context = {
                **self._functions,
                "record": record,
            }

            # Execute the compute script safely
            result = SafeEvaluator.evaluate(compute_script, context)
            return result

        except Exception as e:
            logger.error(f"Error computing field {field_def.get('name')}: {e}")
            return None

    def get_dependencies(self, field_def: dict) -> list:
        """Get list of fields this computed field depends on."""
        depends_on = field_def.get("depends_on", "")
        if not depends_on:
            return []

        return [d.strip() for d in depends_on.split(",") if d.strip()]

    def is_stale(self, record: dict, field_def: dict) -> bool:
        """Check if computed field needs to be recalculated.

        For now, always recalculate. In production, could track
        which fields changed and compare with dependencies.
        """
        return True


# Convenience function to compute a field value
def compute_field_value(record: dict, field_def: dict) -> Any:
    """Convenience function to compute a field value."""
    engine = get_computed_engine()
    return engine.compute(record, field_def)