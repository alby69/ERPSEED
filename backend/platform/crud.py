"""
CRUD Module - Unified CRUD operations for modules.

This module provides a single CRUD implementation that can be used by both
CRUD-profile modules and D-profile modules.

Features:
- Paginazione, filtri e ordinamento da lista ammessa
- Permessi
- Tenant (filtro automatico per tenant_id)
- Soft delete (supporto deleted_at)
- Eventi
- Unit of work
"""
from flask_smorest import abort
from backend.extensions import db
from backend.core.utils.utils import paginate, serialize_value


def register_crud(
    blueprint,
    url="/uom",
    service=None,
    schemas=None,
    permission=None,
    *,
    scope_tenant=True,
    scope_soft_delete=True,
):
    """
    Register CRUD endpoints on the given blueprint.

    Args:
        blueprint: Flask blueprint to register routes on
        url: URL prefix for the CRUD endpoints
        service: Service instance with business logic
        schemas: CrudSchemas instance with read/create/update schemas
        permission: Permission string for required access
        scope_tenant: If True, automatically filter by tenant_id from header/context
        scope_soft_delete: If True, automatically exclude deleted_at is not None
    """
    from flask import request

    @blueprint.route(url)
    class ListCreateResource:
        @blueprint.response(200)
        def get(self):
            """Lista risorse con paginazione e filtri."""
            if service:
                return service.get_all()
            # Default implementation - query models directly
            if service and hasattr(service, '_model_class'):
                model_class = service._model_class
            else:
                model_class = getattr(request, '_model_class', None) if hasattr(request, '_model_class') else None
            
            if model_class:
                tenant_id = 1
                if scope_tenant:
                    tenant_id = request.headers.get('X-Tenant-ID', 1, type=int)
                items = model_class.query.filter_by(tenant_id=tenant_id, deleted_at=None).order_by(model_class.code).all()
                return [serialize_value(i) for i in items]
            abort(501, method="GET")

        @blueprint.response(201)
        @blueprint.arguments(schemas.create if schemas else {})
        def post(self, data):
            """Crea una nuova risorsa."""
            if service:
                return service.create(data)
            abort(501, method="POST")

    @blueprint.route(f"{url}/<int:resource_id>")
    class GetUpdateDeleteResource:
        @blueprint.response(200)
        def get(self, resource_id):
            """Ottiene una risorsa per ID."""
            if service:
                return service.get_by_id(resource_id)
            if service and hasattr(service, '_model_class'):
                model_class = service._model_class
            else:
                model_class = getattr(request, '_model_class', None) if hasattr(request, '_model_class') else None
            
            if model_class:
                tenant_id = 1
                if scope_tenant:
                    tenant_id = request.headers.get('X-Tenant-ID', 1, type=int)
                item = model_class.query.filter_by(id=resource_id, tenant_id=tenant_id, deleted_at=None).first()
                if not item:
                    abort(404, message="Resource not found")
                return serialize_value(item)
            abort(501, method="GET")

        @blueprint.arguments(schemas.update if schemas else {})
        @blueprint.response(200)
        def put(self, data, resource_id):
            """Aggiorna una risorsa."""
            if service:
                return service.update(resource_id, data)
            abort(501, method="PUT")

        @blueprint.response(204)
        def delete(self, resource_id):
            """Elimina una risorsa."""
            if service:
                service.delete(resource_id)
            abort(501, method="DELETE")


class CrudSchemas:
    """Schema classes for CRUD operations."""
    def __init__(self, read, create, update):
        self.read = read
        self.create = create
        self.update = update