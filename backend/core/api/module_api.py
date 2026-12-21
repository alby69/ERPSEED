"""
Module Dynamic API - Routing dinamico per moduli pubblicati.

Espone API automaticamente basate sui modelli contenuti nel modulo:
- CRUD automatico per ogni SysModel
- Possibilità di custom endpoints
"""

from flask import request
from flask.views import MethodView
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_smorest import Blueprint, abort

from backend.extensions import db
from backend.modules.dynamic_api.services.dynamic_api_service import DynamicApiService

blp = Blueprint("module_api", __name__, url_prefix="/api/modules")


class ModuleApiService:
    """Service per gestire le API dei moduli."""

    def __init__(self):
        self.dynamic_api = DynamicApiService()

    def get_module_by_name(self, module_name, projectId):
        """Trova un modulo pubblicato per nome."""
        from backend.core.models.module_record import ModuleRecord as Module
        from backend.modules.projects.infrastructure.models import Project

        module = Module.query.filter(
            Module.name == module_name,
            Module.status == "published",
        ).join(Module.projects).filter(Project.id == projectId).first()  # type: ignore

        if not module:
            abort(404, message=f"Module '{module_name}' not found or not published")

        return module

    def get_module_models(self, module):
        """Ritorna i modelli contenuti nel modulo."""
        # Usa la relazione corretta dal modello Module
        if hasattr(module, "models"):
            return list(module.models)
        return []


module_api_service = ModuleApiService()


def _current_user():
    """Load the authenticated user or abort with 401."""
    from backend.modules.users.infrastructure.models import User

    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        abort(401, message="User not found")
    return user


def _project_id(user):
    """Return the user's current project id (default project 1)."""
    return getattr(user, "current_projectId", None) or 1


def _resolve_module(module_name, model_name=None):
    """Resolve the project and module, and validate ``model_name`` if given."""
    user = _current_user()
    projectId = _project_id(user)
    module = module_api_service.get_module_by_name(module_name, projectId)

    if model_name is not None:
        model_names = [m.name for m in module_api_service.get_module_models(module)]
        if model_name not in model_names:
            abort(
                404,
                message=f"Model '{model_name}' not found in module '{module_name}'",
            )

    return projectId, module


@blp.route("/<string:module_name>")
class ModuleApiRoot(MethodView):
    """Root endpoint per il modulo."""

    @blp.doc(security=[{"jwt": []}])
    @jwt_required()
    @blp.response(200, {"type": "object"})
    def get(self, module_name):
        """Info sul modulo e modelli disponibili."""
        _, module = _resolve_module(module_name)
        models = module_api_service.get_module_models(module)

        return {
            "module": {
                "name": module.name,
                "title": module.title,
                "description": module.description,
                "version": module.version,
            },
            "endpoints": {
                "CRUD": {
                    model.name: {
                        "list": f"/api/modules/{module_name}/{model.name}",
                        "get": f"/api/modules/{module_name}/{model.name}/{{id}}",
                        "create": f"/api/modules/{module_name}/{model.name}",
                        "update": f"/api/modules/{module_name}/{model.name}/{{id}}",
                        "delete": f"/api/modules/{module_name}/{model.name}/{{id}}",
                    }
                    for model in models
                },
                "custom": module.api_definition.get("endpoints", [])
                if module.api_definition
                else [],
            },
        }


@blp.route("/<string:module_name>/<string:model_name>")
class ModuleModelList(MethodView):
    """Lista e creazione record per un modello nel modulo."""

    @blp.doc(security=[{"jwt": []}])
    @jwt_required()
    @blp.response(200, {"type": "object"})
    def get(self, module_name, model_name):
        """Lista record del modello."""
        projectId, _ = _resolve_module(module_name, model_name)

        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)

        result, headers = module_api_service.dynamic_api.list_records(
            projectId=projectId, model_name=model_name, page=page, per_page=per_page
        )

        return result, 200, headers

    @blp.doc(security=[{"jwt": []}])
    @jwt_required()
    @blp.response(201, {"type": "object"})
    def post(self, module_name, model_name):
        """Crea un nuovo record nel modello."""
        projectId, _ = _resolve_module(module_name, model_name)
        data = request.get_json() or {}

        result, status = module_api_service.dynamic_api.create_record(
            projectId=projectId, model_name=model_name, data=data
        )

        if status != 201:
            abort(status, message=result.get("message", "Error creating record."))
        return result


@blp.route("/<string:module_name>/<string:model_name>/<int:itemId>")
class ModuleModelDetail(MethodView):
    """Dettaglio, aggiornamento e cancellazione record."""

    @blp.doc(security=[{"jwt": []}])
    @jwt_required()
    @blp.response(200, {"type": "object"})
    def get(self, module_name, model_name, itemId):
        """Leggi un record."""
        projectId, _ = _resolve_module(module_name, model_name)

        return module_api_service.dynamic_api.get_record(
            projectId=projectId, model_name=model_name, itemId=itemId
        )

    @blp.doc(security=[{"jwt": []}])
    @jwt_required()
    @blp.response(200, {"type": "object"})
    def put(self, module_name, model_name, itemId):
        """Aggiorna un record."""
        projectId, _ = _resolve_module(module_name, model_name)
        data = request.get_json() or {}

        return module_api_service.dynamic_api.update_record(
            projectId=projectId, model_name=model_name, itemId=itemId, data=data
        )

    @blp.doc(security=[{"jwt": []}])
    @jwt_required()
    @blp.response(204)
    def delete(self, module_name, model_name, itemId):
        """Elimina un record."""
        projectId, _ = _resolve_module(module_name, model_name)

        module_api_service.dynamic_api.delete_record(
            projectId=projectId, model_name=model_name, itemId=itemId
        )

        return "", 204
