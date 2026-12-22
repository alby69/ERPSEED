import contextlib
import json
import re

from backend.core.services.security.safe_evaluator import SafeEvaluator
from backend.core.utils.utils import serialize_value


class ResultProcessor:
    """Handles processing of raw database results into structured data."""

    # Single reusable evaluator instance
    _evaluator = SafeEvaluator()

    @staticmethod
    def evaluate_formulas(record, sys_model):
        """Evaluate formula fields for a record.

        Uses SafeEvaluator instead of eval() to prevent code execution
        vulnerabilities from user-defined formulas.

        Acceptance criteria:
        - No code execution via eval/exec
        - Only mathematical and logical operations allowed
        - Formula validation at save time (builder/sys_api.py)
        - Admin-only access to create/modify formulas
        """
        formula_fields = [
            f for f in sys_model.fields if f.type == "formula" and f.formula
        ]
        if not formula_fields:
            return record

        # Find placeholders in all formula fields
        all_placeholders = set()
        for field in formula_fields:
            placeholders = re.findall(r"\{(\w+)\}", field.formula)
            all_placeholders.update(placeholders)

        context = {p: record.get(p) for p in all_placeholders}

        # Numeric context values
        for key, val in context.items():
            with contextlib.suppress(ValueError, TypeError):
                context[key] = float(val if val is not None else 0)

        for field in formula_fields:
            try:
                # Use SafeEvaluator instead of eval()
                expression = re.sub(r"\{(\w+)\}", r"\1", field.formula)
                result = ResultProcessor._evaluator.evaluate(expression, context)
                record[field.name] = result
            except Exception:
                record[field.name] = None
        return record

    @staticmethod
    def _evaluator_evaluate(expression, context):
        """Static wrapper for SafeEvaluator.evaluate."""
        return ResultProcessor._evaluator.evaluate(expression, context)

    @classmethod
    def process_results(cls, raw_results, relation_fields, sys_model):
        """Process flat results into nested objects with formulas."""
        if not raw_results:
            return []

        is_single = not isinstance(raw_results, list)
        results_list = [raw_results] if is_single else raw_results

        processed_list = []
        field_types = {f.name: f.type for f in sys_model.fields}

        for raw_row in results_list:
            processed_row = {}
            nested_objects = {}

            for key, value in raw_row.items():
                safe_value = serialize_value(value)
                is_relational = False
                for rel_field_name, rel_info in relation_fields.items():
                    prefix = rel_info["label_prefix"]
                    if key.startswith(prefix):
                        original_field_name = key[len(prefix):]
                        if rel_field_name not in nested_objects:
                            nested_objects[rel_field_name] = {}
                            nested_objects[rel_field_name][
                                original_field_name
                            ] = safe_value
                            is_relational = True
                            break
                if not is_relational:
                    val = safe_value
                    if field_types.get(key) == "tags" and isinstance(val, str):
                        with contextlib.suppress(BaseException):
                            val = json.loads(val)
                    processed_row[key] = val

            for rel_field_name, nested_data in nested_objects.items():
                object_name = (
                    rel_field_name[:-3]
                    if rel_field_name.endswith("_id")
                    else rel_field_name
                )
                processed_row[object_name] = (
                    nested_data
                    if not all(v is None for v in nested_data.values())
                    else None
                )

            processed_row = cls.evaluate_formulas(processed_row, sys_model)
            processed_list.append(processed_row)

        return processed_list[0] if is_single else processed_list