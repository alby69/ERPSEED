import json
from datetime import datetime

import logging

logger = logging.getLogger(__name__)


def trigger_webhook(event: str, data: dict, async_mode: bool = True):
    """Emit ``event`` on the single domain event bus.

    Webhook delivery, workflow automation, audit and cache invalidation are
    consumers registered on the canonical bus; producers only publish. The
    legacy ``async_mode`` flag is accepted for backwards compatibility and no
    longer changes dispatch.
    """
    _ = async_mode
    try:
        from backend.shared.events import DomainEvent, get_event_bus

        event_bus = get_event_bus()
        domain_event = DomainEvent(event_type=event, payload=data or {})
        event_bus.publish(domain_event)
    except Exception:
        logger.exception("EventBus publish failed for event '%s'", event)

def on_user_created(user):
    trigger_webhook("user.created", {
        "id": user.id,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": user.role
    })

def on_user_updated(user):
    trigger_webhook("user.updated", {
        "id": user.id,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": user.role
    })

def on_user_deleted(userId, email):
    trigger_webhook("user.deleted", {"id": userId, "email": email})

def on_project_created(project):
    trigger_webhook("project.created", {"id": project.id, "name": project.name})

def on_project_updated(project):
    trigger_webhook("project.updated", {"id": project.id, "name": project.name})

def on_project_deleted(projectId, name):
    trigger_webhook("project.deleted", {"id": projectId, "name": name})

def on_model_created(model):
    trigger_webhook("model.created", {"id": model.id, "name": model.name})

def on_model_updated(model):
    trigger_webhook("model.updated", {"id": model.id, "name": model.name})

def on_model_deleted(modelId, name):
    trigger_webhook("model.deleted", {"id": modelId, "name": name})

def on_record_created(model_name, record_id, data, projectId):
    trigger_webhook("record.created", {"model": model_name, "record_id": record_id, "projectId": projectId, "data": data})

def on_record_updated(model_name, record_id, data, projectId):
    trigger_webhook("record.updated", {"model": model_name, "record_id": record_id, "projectId": projectId, "data": data})

def on_record_deleted(model_name, record_id, projectId):
    trigger_webhook("record.deleted", {"model": model_name, "record_id": record_id, "projectId": projectId})
