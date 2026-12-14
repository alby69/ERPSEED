import contextlib

from flask_smorest import abort
from sqlalchemy import delete, insert, update

from backend.core.events.triggers import on_record_created, on_record_deleted, on_record_updated
from backend.core.utils.utils import get_table_object, serialize_value
from backend.extensions import db
from backend.modules.builder.infrastructure.models import SysModel


class RecordCommandHandler:
    def handle_create(self, cmd):
        sys_model = SysModel.query.filter_by(projectId=cmd.projectId, name=cmd.model_name).first()
        if not sys_model:
            abort(404, message=f"Model '{cmd.model_name}' not found.")

        schema_name = f"project_{cmd.projectId}"
        table = get_table_object(cmd.model_name, schema=schema_name)

        # Simple validation & mapping (extracted from old service)
        validated_data = {}
        for field in sys_model.fields:
            if field.type in ["formula", "summary", "lookup", "calculated", "lines"]:
                continue
            val = cmd.data.get(field.technical_name or field.name)
            if val is not None:
                validated_data[field.name] = val

        stmt = insert(table).values(validated_data).returning(table)
        result = db.session.execute(stmt).mappings().one()

        db.session.commit()
        result_dict = {k: serialize_value(v) for k, v in dict(result).items()}

        with contextlib.suppress(Exception):
            on_record_created(cmd.model_name, result.id, result_dict, cmd.projectId)

        return result_dict

    def handle_update(self, cmd):
        schema_name = f"project_{cmd.projectId}"
        table = get_table_object(cmd.model_name, schema=schema_name)

        stmt = update(table).where(table.c.id == cmd.itemId).values(cmd.data).returning(table)
        result = db.session.execute(stmt).mappings().one()
        db.session.commit()

        result_dict = {k: serialize_value(v) for k, v in dict(result).items()}
        with contextlib.suppress(Exception):
            on_record_updated(cmd.model_name, cmd.itemId, result_dict, cmd.projectId)
        return result_dict

    def handle_delete(self, cmd):
        schema_name = f"project_{cmd.projectId}"
        table = get_table_object(cmd.model_name, schema=schema_name)

        stmt = delete(table).where(table.c.id == cmd.itemId)
        db.session.execute(stmt)
        db.session.commit()

        with contextlib.suppress(Exception):
            on_record_deleted(cmd.model_name, cmd.itemId, cmd.projectId)
        return True
