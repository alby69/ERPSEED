# mypy: disable-error-code="no-redef"
"""
ERPSeed Utility Module
----------------------
This module provides centralized utility functions for the ERPSeed platform,
including database query helpers (filtering, sorting, pagination),
dynamic schema generation (SQLAlchemy), and data serialization.
"""

import contextlib
import decimal
import json
from datetime import date, datetime

from flask import request
from flask_smorest import abort
from sqlalchemy import Table, asc, desc, func, inspect, or_

from backend.extensions import db

# Internal imports for models usually happen inside functions to avoid circularity


def safe_json_parse(value, default=None):
    """
    Safely parses a JSON string or returns the value if it's already a dictionary or list.

    Args:
        value: The value to parse.
        default: The default value to return if parsing fails.

    Returns:
        The parsed object or the default value.
    """
    if not value:
        return default
    if isinstance(value, (dict, list)):
        return value
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return default


def check_unique(model, field, value, exclude_id=None):
    """
    Check if a value is unique for a given model field.
    (Fase 1.2 Utility)
    """
    query = model.query.filter(getattr(model, field) == value)
    if exclude_id:
        query = query.filter(model.id != exclude_id)
    return query.first() is None


def _get_model_column(model, name):
    """Get a SQLAlchemy column from a model by name, handling accented/unusual names."""
    col = getattr(model, name, None)
    if col is not None:
        return col
    return model.__table__.columns.get(name) if hasattr(model, "__table__") else None


def apply_filters(query, model, search_fields, relation_filters=None):
    """Apply text search filters (q, search_field, search_value) and dropdown filters (filter_<field>) to the query.

    Args:
        query: SQLAlchemy query
        model: SQLAlchemy model class
        search_fields: list of field names for global/field-specific text search
        relation_filters: dict mapping field names to callable(query, list_of_values) -> query
                          for filtering on related models (e.g. N:N relationships)
    """
    # Global search
    q = request.args.get("q")
    if q and search_fields:
        filters = []
        for field in search_fields:
            col = _get_model_column(model, field)
            if col is not None:
                filters.append(col.ilike(f"%{q}%"))
        if filters:
            query = query.filter(or_(*filters))

    # Specific field search (text)
    search_field = request.args.get("search_field")
    search_value = request.args.get("search_value")
    if search_field and search_value:
        col = _get_model_column(model, search_field)
        if col is not None:
            query = query.filter(col.ilike(f"%{search_value}%"))

    # Dropdown filters: filter_<field>=value1,value2,...
    for key in request.args:
        if key.startswith("filter_"):
            field_name = key[7:]  # strip "filter_"
            raw_value = request.args.get(key)
            if not raw_value:
                continue
            values = [v.strip() for v in raw_value.split(",") if v.strip()]
            if not values:
                continue
            # Try relation_filters first, then direct column
            if relation_filters and field_name in relation_filters:
                query = relation_filters[field_name](query, values)
            else:
                col = _get_model_column(model, field_name)
                if col is not None:
                    # Try int cast for ID-like fields, fallback to string
                    try:
                        int_values = [int(v) for v in values]
                        query = query.filter(col.in_(int_values))
                    except (ValueError, TypeError):
                        query = query.filter(col.in_(values))

    return query


def apply_sorting(query, model, default_sort_column=None):
    """Apply sorting to the query based on sort_by and sort_order."""
    sort_by = request.args.get("sort_by", default_sort_column)
    sort_order = request.args.get("sort_order", "asc")

    if sort_by:
        column = _get_model_column(model, sort_by)
        if column is not None:
            if sort_order == "desc":
                query = query.order_by(desc(column))
            else:
                query = query.order_by(asc(column))
    return query


def apply_date_filters(query, model, date_field="created_at"):
    """Apply date range filters (date_from, date_to)."""
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")

    if hasattr(model, date_field):
        column = getattr(model, date_field)
        if date_from:
            query = query.filter(column >= date_from)
        if date_to:
            query = query.filter(func.date(column) <= date_to)
    return query


def _get_type_mapping():
    return {
        "string": "VARCHAR(255)",
        "text": "TEXT",
        "integer": "INTEGER",
        "float": "FLOAT",
        "boolean": "BOOLEAN",
        "date": "DATE",
        "datetime": "TIMESTAMP",
        "relation": "INTEGER",
        "select": "VARCHAR(255)",
        "file": "VARCHAR(255)",
        "image": "VARCHAR(255)",
        "decimal": "NUMERIC",
        "currency": "FLOAT",
        "tags": "TEXT",
        "color": "VARCHAR(20)",
    }


def _build_column_definition(field):
    """Helper to build a single column's SQL definition string from a SysField."""
    type_mapping = _get_type_mapping()

    if field.type in ["formula", "summary", "lookup", "calculated"]:
        return None

    column_type = type_mapping.get(field.type)
    if not column_type:
        return None

    column_def = f'"{field.name}" {column_type}'
    if field.required:
        column_def += " NOT NULL"

    if field.is_unique:
        column_def += " UNIQUE"

    if field.default_value is not None and field.default_value != "":
        if field.type in [
            "string",
            "text",
            "date",
            "datetime",
            "select",
            "file",
            "image",
        ]:
            escaped_default = field.default_value.replace("'", "''")
            column_def += f" DEFAULT '{escaped_default}'"
        else:
            column_def += f" DEFAULT {field.default_value}"

    return column_def


def _get_foreign_key_definition(field, schema=None):
    """Helper to build a FOREIGN KEY constraint string."""
    if field.type == "relation" and field.options:
        try:
            options = json.loads(field.options)
            target_table = options.get("target_table")
            if target_table and target_table.isidentifier():
                target = (
                    f'"{schema}"."{target_table}"' if schema else f'"{target_table}"'
                )
                return f'FOREIGN KEY ("{field.name}") REFERENCES {target}(id) ON DELETE SET NULL'
        except (json.JSONDecodeError, KeyError):
            pass
    return None


def generate_create_table_sql(sys_model, schema=None):
    """
    Generate a 'CREATE TABLE' SQL string from a SysModel object, handling relations.
    """
    is_sqlite = False
    with contextlib.suppress(Exception):
        is_sqlite = (db.engine.dialect.name == "sqlite")

    if is_sqlite:
        schema = None
    _get_type_mapping()

    table_name = sys_model.name
    if not table_name or not table_name.isidentifier():
        raise ValueError(f"Invalid table name: {table_name}")

    id_column = (
        "id INTEGER PRIMARY KEY AUTOINCREMENT"
        if is_sqlite
        else "id SERIAL PRIMARY KEY"
    )
    timestamp_type = (
        "DATETIME DEFAULT CURRENT_TIMESTAMP"
        if is_sqlite
        else "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP"
    )
    columns = [
        id_column,
        f"created_at {timestamp_type}",
        f"updated_at {timestamp_type}",
    ]
    foreign_keys = []

    for field in sys_model.fields:
        if not field.name or not field.name.isidentifier():
            continue

        col_def = _build_column_definition(field)
        if col_def:
            columns.append(col_def)

        fk_def = _get_foreign_key_definition(field, schema=schema)
        if fk_def:
            foreign_keys.append(fk_def)

    all_definitions = columns + foreign_keys

    full_table_name = f'"{schema}"."{table_name}"' if schema else f'"{table_name}"'
    sql = (
        f"CREATE TABLE IF NOT EXISTS {full_table_name} (\n    "
        + ",\n    ".join(all_definitions)
        + "\n);"
    )
    return sql


def generate_schema_diff_sql(sys_model, db_engine, schema=None):
    """
    Compares a SysModel to the live database schema and generates ALTER TABLE statements.
    """
    if db_engine.dialect.name == "sqlite":
        schema = None
    inspector = inspect(db_engine)
    table_name = sys_model.name

    if not inspector.has_table(table_name, schema=schema):
        return [generate_create_table_sql(sys_model, schema=schema)]

    sql_commands = []
    db_columns = {
        c["name"]: c for c in inspector.get_columns(table_name, schema=schema)
    }
    model_fields = {
        f.name: f
        for f in sys_model.fields
        if f.type not in ["formula", "summary", "lookup", "calculated"]
    }
    type_mapping = _get_type_mapping()

    table_identifier = f'"{schema}"."{table_name}"' if schema else f'"{table_name}"'

    db_unique_constraints = inspector.get_unique_constraints(table_name, schema=schema)
    {
        uc["column_names"][0]: uc["name"]
        for uc in db_unique_constraints
        if len(uc["column_names"]) == 1
    }

    db_foreign_keys = inspector.get_foreign_keys(table_name, schema=schema)
    {
        fk["constrained_columns"][0]: fk["name"]
        for fk in db_foreign_keys
        if len(fk["constrained_columns"]) == 1
    }

    db_column_names = set(db_columns.keys()) - {"id", "created_at", "updated_at"}
    model_field_names = set(model_fields.keys())

    for field_name in model_field_names - db_column_names:
        field = model_fields[field_name]
        col_def = _build_column_definition(field)
        if col_def:
            sql_commands.append(f"ALTER TABLE {table_identifier} ADD COLUMN {col_def};")

    for col_name in db_column_names - model_field_names:
        sql_commands.append(
            f'ALTER TABLE {table_identifier} DROP COLUMN "{col_name}" CASCADE;'
        )

    for field_name in model_field_names.intersection(db_column_names):
        field = model_fields[field_name]
        db_col = db_columns[field_name]

        is_db_nullable = db_col.get("nullable", True)
        if field.required and is_db_nullable:
            sql_commands.append(
                f'ALTER TABLE {table_identifier} ALTER COLUMN "{field_name}" SET NOT NULL;'
            )
        elif not field.required and not is_db_nullable:
            sql_commands.append(
                f'ALTER TABLE {table_identifier} ALTER COLUMN "{field_name}" DROP NOT NULL;'
            )

        target_type_str = type_mapping.get(field.type)
        if target_type_str:
            target_base_type = target_type_str.split("(")[0]
            current_db_type = str(db_col["type"]).upper()

            if (
                target_base_type not in current_db_type
                and current_db_type not in target_type_str
            ):
                using_clause = f'USING "{field_name}"::{target_type_str}'
                if field.type == "boolean":
                    using_clause = f"USING CASE WHEN \"{field_name}\" IN ('true', '1', 't', 'y', 'yes') THEN TRUE ELSE FALSE END"

                sql_commands.append(
                    f'ALTER TABLE {table_identifier} ALTER COLUMN "{field_name}" TYPE {target_type_str} {using_clause};'
                )

    return sql_commands


def get_table_object(model_name, schema=None):
    """Reflect the database and return a SQLAlchemy Table object."""
    if db.engine.dialect.name == "sqlite":
        schema = None
    try:
        return Table(
            model_name,
            db.metadata,
            autoload_with=db.engine,
            schema=schema,
            extend_existing=True,
        )
    except Exception:
        abort(
            404,
            message=f"Table '{model_name}' not found in the database. Please generate it first.",
        )


def serialize_value(value):
    """Convert special types (dates, decimals) to JSON-serializable formats."""
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, decimal.Decimal):
        return float(value)
    return value


def check_unique(model, field, value, exclude_id=None):
    """
    Check if a value is unique for a given model field.
    (Fase 1.2 Utility)
    """
    query = model.query.filter(getattr(model, field) == value)
    if exclude_id:
        query = query.filter(model.id != exclude_id)
    return query.first() is None


def _get_model_column(model, name):
    """Get a SQLAlchemy column from a model by name, handling accented/unusual names."""
    col = getattr(model, name, None)
    if col is not None:
        return col
    return model.__table__.columns.get(name) if hasattr(model, "__table__") else None


def apply_filters(query, model, search_fields, relation_filters=None):
    """Apply text search filters (q, search_field, search_value) and dropdown filters (filter_<field>) to the query.

    Args:
        query: SQLAlchemy query
        model: SQLAlchemy model class
        search_fields: list of field names for global/field-specific text search
        relation_filters: dict mapping field names to callable(query, list_of_values) -> query
                          for filtering on related models (e.g. N:N relationships)
    """
    # Global search
    q = request.args.get("q")
    if q and search_fields:
        filters = []
        for field in search_fields:
            col = _get_model_column(model, field)
            if col is not None:
                filters.append(col.ilike(f"%{q}%"))
        if filters:
            query = query.filter(or_(*filters))

    # Specific field search (text)
    search_field = request.args.get("search_field")
    search_value = request.args.get("search_value")
    if search_field and search_value:
        col = _get_model_column(model, search_field)
        if col is not None:
            query = query.filter(col.ilike(f"%{search_value}%"))

    # Dropdown filters: filter_<field>=value1,value2,...
    for key in request.args:
        if key.startswith("filter_"):
            field_name = key[7:]  # strip "filter_"
            raw_value = request.args.get(key)
            if not raw_value:
                continue
            values = [v.strip() for v in raw_value.split(",") if v.strip()]
            if not values:
                continue
            # Try relation_filters first, then direct column
            if relation_filters and field_name in relation_filters:
                query = relation_filters[field_name](query, values)
            else:
                col = _get_model_column(model, field_name)
                if col is not None:
                    # Try int cast for ID-like fields, fallback to string
                    try:
                        int_values = [int(v) for v in values]
                        query = query.filter(col.in_(int_values))
                    except (ValueError, TypeError):
                        query = query.filter(col.in_(values))

    return query


def apply_sorting(query, model, default_sort_column=None):
    """Apply sorting to the query based on sort_by and sort_order."""
    sort_by = request.args.get("sort_by", default_sort_column)
    sort_order = request.args.get("sort_order", "asc")

    if sort_by:
        column = _get_model_column(model, sort_by)
        if column is not None:
            if sort_order == "desc":
                query = query.order_by(desc(column))
            else:
                query = query.order_by(asc(column))
    return query


def apply_date_filters(query, model, date_field="created_at"):
    """Apply date range filters (date_from, date_to)."""
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")

    if hasattr(model, date_field):
        column = getattr(model, date_field)
        if date_from:
            query = query.filter(column >= date_from)
        if date_to:
            query = query.filter(func.date(column) <= date_to)
    return query


def _get_type_mapping():
    return {
        "string": "VARCHAR(255)",
        "text": "TEXT",
        "integer": "INTEGER",
        "float": "FLOAT",
        "boolean": "BOOLEAN",
        "date": "DATE",
        "datetime": "TIMESTAMP",
        "relation": "INTEGER",
        "select": "VARCHAR(255)",
        "file": "VARCHAR(255)",
        "image": "VARCHAR(255)",
        "decimal": "NUMERIC",
        "currency": "FLOAT",
        "tags": "TEXT",
        "color": "VARCHAR(20)",
    }


def _build_column_definition(field):
    """Helper to build a single column's SQL definition string from a SysField."""
    type_mapping = _get_type_mapping()

    if field.type in ["formula", "summary", "lookup", "calculated"]:
        return None

    column_type = type_mapping.get(field.type)
    if not column_type:
        return None

    column_def = f'"{field.name}" {column_type}'
    if field.required:
        column_def += " NOT NULL"

    if field.is_unique:
        column_def += " UNIQUE"

    if field.default_value is not None and field.default_value != "":
        if field.type in [
            "string",
            "text",
            "date",
            "datetime",
            "select",
            "file",
            "image",
        ]:
            escaped_default = field.default_value.replace("'", "''")
            column_def += f" DEFAULT '{escaped_default}'"
        else:
            column_def += f" DEFAULT {field.default_value}"

    return column_def


def _get_foreign_key_definition(field, schema=None):
    """Helper to build a FOREIGN KEY constraint string."""
    if field.type == "relation" and field.options:
        try:
            options = json.loads(field.options)
            target_table = options.get("target_table")
            if target_table and target_table.isidentifier():
                target = (
                    f'"{schema}"."{target_table}"' if schema else f'"{target_table}"'
                )
                return f'FOREIGN KEY ("{field.name}") REFERENCES {target}(id) ON DELETE SET NULL'
        except (json.JSONDecodeError, KeyError):
            pass
    return None


def generate_create_table_sql(sys_model, schema=None):
    """
    Generate a 'CREATE TABLE' SQL string from a SysModel object, handling relations.
    """
    is_sqlite = False
    with contextlib.suppress(Exception):
        is_sqlite = (db.engine.dialect.name == "sqlite")

    if is_sqlite:
        schema = None
    _get_type_mapping()

    table_name = sys_model.name
    if not table_name or not table_name.isidentifier():
        raise ValueError(f"Invalid table name: {table_name}")

    id_column = (
        "id INTEGER PRIMARY KEY AUTOINCREMENT"
        if is_sqlite
        else "id SERIAL PRIMARY KEY"
    )
    timestamp_type = (
        "DATETIME DEFAULT CURRENT_TIMESTAMP"
        if is_sqlite
        else "TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP"
    )
    columns = [
        id_column,
        f"created_at {timestamp_type}",
        f"updated_at {timestamp_type}",
    ]
    foreign_keys = []

    for field in sys_model.fields:
        if not field.name or not field.name.isidentifier():
            continue

        col_def = _build_column_definition(field)
        if col_def:
            columns.append(col_def)

        fk_def = _get_foreign_key_definition(field, schema=schema)
        if fk_def:
            foreign_keys.append(fk_def)

    all_definitions = columns + foreign_keys

    full_table_name = f'"{schema}"."{table_name}"' if schema else f'"{table_name}"'
    sql = (
        f"CREATE TABLE IF NOT EXISTS {full_table_name} (\n    "
        + ",\n    ".join(all_definitions)
        + "\n);"
    )
    return sql


def generate_schema_diff_sql(sys_model, db_engine, schema=None):
    """
    Compares a SysModel to the live database schema and generates ALTER TABLE statements.
    """
    if db_engine.dialect.name == "sqlite":
        schema = None
    inspector = inspect(db_engine)
    table_name = sys_model.name

    if not inspector.has_table(table_name, schema=schema):
        return [generate_create_table_sql(sys_model, schema=schema)]

    sql_commands = []
    db_columns = {
        c["name"]: c for c in inspector.get_columns(table_name, schema=schema)
    }
    model_fields = {
        f.name: f
        for f in sys_model.fields
        if f.type not in ["formula", "summary", "lookup", "calculated"]
    }
    type_mapping = _get_type_mapping()

    table_identifier = f'"{schema}"."{table_name}"' if schema else f'"{table_name}"'

    db_unique_constraints = inspector.get_unique_constraints(table_name, schema=schema)
    {
        uc["column_names"][0]: uc["name"]
        for uc in db_unique_constraints
        if len(uc["column_names"]) == 1
    }

    db_foreign_keys = inspector.get_foreign_keys(table_name, schema=schema)
    {
        fk["constrained_columns"][0]: fk["name"]
        for fk in db_foreign_keys
        if len(fk["constrained_columns"]) == 1
    }

    db_column_names = set(db_columns.keys()) - {"id", "created_at", "updated_at"}
    model_field_names = set(model_fields.keys())

    for field_name in model_field_names - db_column_names:
        field = model_fields[field_name]
        col_def = _build_column_definition(field)
        if col_def:
            sql_commands.append(f"ALTER TABLE {table_identifier} ADD COLUMN {col_def};")

    for col_name in db_column_names - model_field_names:
        sql_commands.append(
            f'ALTER TABLE {table_identifier} DROP COLUMN "{col_name}" CASCADE;'
        )

    for field_name in model_field_names.intersection(db_column_names):
        field = model_fields[field_name]
        db_col = db_columns[field_name]

        is_db_nullable = db_col.get("nullable", True)
        if field.required and is_db_nullable:
            sql_commands.append(
                f'ALTER TABLE {table_identifier} ALTER COLUMN "{field_name}" SET NOT NULL;'
            )
        elif not field.required and not is_db_nullable:
            sql_commands.append(
                f'ALTER TABLE {table_identifier} ALTER COLUMN "{field_name}" DROP NOT NULL;'
            )

        target_type_str = type_mapping.get(field.type)
        if target_type_str:
            target_base_type = target_type_str.split("(")[0]
            current_db_type = str(db_col["type"]).upper()

            if (
                target_base_type not in current_db_type
                and current_db_type not in target_type_str
            ):
                using_clause = f'USING "{field_name}"::{target_type_str}'
                if field.type == "boolean":
                    using_clause = f"USING CASE WHEN \"{field_name}\" IN ('true', '1', 't', 'y', 'yes') THEN TRUE ELSE FALSE END"

                sql_commands.append(
                    f'ALTER TABLE {table_identifier} ALTER COLUMN "{field_name}" TYPE {target_type_str} {using_clause};'
                )

    return sql_commands


def get_table_object(model_name, schema=None):
    """Reflect the database and return a SQLAlchemy Table object."""
    if db.engine.dialect.name == "sqlite":
        schema = None
    try:
        return Table(
            model_name,
            db.metadata,
            autoload_with=db.engine,
            schema=schema,
            extend_existing=True,
        )
    except Exception:
        abort(
            404,
            message=f"Table '{model_name}' not found in the database. Please generate it first.",
        )


def serialize_value(value):
    """Convert special types (dates, decimals) to JSON-serializable formats."""
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, decimal.Decimal):
        return float(value)
    return value


def safe_json_parse(value, default=None):
    """Safely parse JSON string."""
    if not value:
        return default
    if isinstance(value, (dict, list)):
        return value
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return default


def check_unique(model, field, value, exclude_id=None):
    """Check if a value is unique for a given model field."""
    query = model.query.filter(getattr(model, field) == value)
    if exclude_id:
        query = query.filter(model.id != exclude_id)
    return query.first() is None


def paginate(query, page=None, per_page=None):
    """
    Paginates a SQLAlchemy query and prepares standardized headers for the frontend.

    Args:
        query: The SQLAlchemy query object.
        page (int, optional): The page number.
        per_page (int, optional): Items per page.

    Returns:
        tuple: (list of items, dictionary of headers)
    """
    page = page or request.args.get("page", 1, type=int)
    per_page = per_page or request.args.get("per_page", 10, type=int)

    # Cap per_page to 100
    per_page = min(per_page, 100)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    headers = {
        "X-Total-Count": str(pagination.total),
        "X-Pages": str(pagination.pages),
        "X-Current-Page": str(pagination.page),
        "X-Per-Page": str(pagination.per_page),
    }

    start = (pagination.page - 1) * pagination.per_page
    end = start + len(pagination.items) - 1
    if pagination.total == 0:
        headers["Content-Range"] = "items */0"
    else:
        if len(pagination.items) == 0:
            headers["Content-Range"] = f"items */{pagination.total}"
        else:
            headers["Content-Range"] = f"items {start}-{end}/{pagination.total}"

    return pagination.items, headers


def log_audit(userId, model_name, record_id, action, changes=None, tenant_id=1):
    """Logs an audit entry."""
    try:
        from backend.core.models.audit import AuditLog

        log = AuditLog(
            userId=userId,
            tenant_id=tenant_id,
            resource_type=model_name,
            resource_id=record_id,
            action=action,
            changes=json.dumps(changes, default=str) if changes else None,
        )
        db.session.add(log)
    except ImportError:
        pass  # Fallback for envs without AuditLog
