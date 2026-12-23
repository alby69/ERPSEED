from flask import request, jsonify
from flask.views import MethodView
from flask_smorest import Blueprint, abort

from backend.extensions import db
from backend.modules.uom.infrastructure.models import UnitOfMeasure
from backend.platform.crud import CrudSchemas
from backend.core.utils.utils import serialize_value

blp = Blueprint("uom", __name__, description="Units of Measure API")

# Define schema classes with explicit fields (marshmallow 4.x compatibility)
from marshmallow import Schema, fields

class UomRead(Schema):
    id = fields.Int()
    tenant_id = fields.Int()
    code = fields.Str()
    name = fields.Str()
    symbol = fields.Str()
    description = fields.Str()
    is_active = fields.Bool()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()

class UomCreate(Schema):
    code = fields.Str()
    name = fields.Str()
    symbol = fields.Str()
    description = fields.Str()
    is_active = fields.Bool()

class UomUpdate(Schema):
    code = fields.Str()
    name = fields.Str()
    symbol = fields.Str()
    description = fields.Str()
    is_active = fields.Bool()

# Create schemas instance - used by register_crud if module chooses to use it
schemas = CrudSchemas(
    read=UomRead,
    create=UomCreate,
    update=UomUpdate,
)


@blp.route("/api/v1/units-of-measure")
class UomList(MethodView):
    @blp.response(200)
    def get(self):
        """Lista risorse con paginazione e filtri."""
        tenant_id = request.headers.get('X-Tenant-ID', 1, type=int)
        items = UnitOfMeasure.query.filter_by(tenant_id=tenant_id, deleted_at=None).order_by(UnitOfMeasure.code).all()
        return jsonify([{
            "id": i.id, "tenant_id": i.tenant_id, "code": i.code,
            "name": i.name, "symbol": i.symbol, "description": i.description,
            "is_active": i.is_active, "created_at": serialize_value(i.created_at),
            "updated_at": serialize_value(i.updated_at)
        } for i in items])

    @blp.response(201)
    @blp.arguments(UomCreate)
    def post(self, data):
        """Crea una nuova risorsa."""
        tenant_id = request.headers.get('X-Tenant-ID', 1, type=int)
        code = data.get("code")
        name = data.get("name")
        if not code or not name:
            abort(400, message="code and name are required")
        existing = UnitOfMeasure.query.filter_by(tenant_id=tenant_id, code=code, deleted_at=None).first()
        if existing:
            abort(400, message=f"UoM with code '{code}' already exists")
        data["tenant_id"] = tenant_id
        item = UnitOfMeasure(**data)
        db.session.add(item)
        db.session.commit()
        return jsonify({
            "id": item.id, "tenant_id": item.tenant_id, "code": item.code,
            "name": item.name, "symbol": item.symbol, "description": item.description,
            "is_active": item.is_active, "created_at": serialize_value(item.created_at),
            "updated_at": serialize_value(item.updated_at)
        }), 201


@blp.route("/api/v1/units-of-measure/<int:item_id>")
class UomDetail(MethodView):
    @blp.response(200)
    def get(self, item_id):
        """Ottiene una risorsa per ID."""
        tenant_id = request.headers.get('X-Tenant-ID', 1, type=int)
        item = UnitOfMeasure.query.filter_by(id=item_id, tenant_id=tenant_id, deleted_at=None).first()
        if not item:
            abort(404, message="Unit of measure not found")
        return jsonify({
            "id": item.id, "tenant_id": item.tenant_id, "code": item.code,
            "name": item.name, "symbol": item.symbol, "description": item.description,
            "is_active": item.is_active, "created_at": serialize_value(item.created_at),
            "updated_at": serialize_value(item.updated_at)
        })

    @blp.arguments(UomUpdate)
    @blp.response(200)
    def put(self, data, item_id):
        """Aggiorna una risorsa."""
        tenant_id = request.headers.get('X-Tenant-ID', 1, type=int)
        item = UnitOfMeasure.query.filter_by(id=item_id, tenant_id=tenant_id, deleted_at=None).first()
        if not item:
            abort(404, message="Unit of measure not found")
        for field in ("code", "name", "symbol", "description", "is_active"):
            if field in data:
                setattr(item, field, data[field])
        db.session.commit()
        return jsonify({
            "id": item.id, "tenant_id": item.tenant_id, "code": item.code,
            "name": item.name, "symbol": item.symbol, "description": item.description,
            "is_active": item.is_active, "created_at": serialize_value(item.created_at),
            "updated_at": serialize_value(item.updated_at)
        })

    @blp.response(204)
    def delete(self, item_id):
        """Elimina una risorsa."""
        tenant_id = request.headers.get('X-Tenant-ID', 1, type=int)
        item = UnitOfMeasure.query.filter_by(id=item_id, tenant_id=tenant_id, deleted_at=None).first()
        if not item:
            abort(404, message="Unit of measure not found")
        db.session.delete(item)
        db.session.commit()
        return "", 204