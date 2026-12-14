from dataclasses import dataclass
from typing import Any


@dataclass
class CreateWorkflowCommand:
    name: str
    description: str | None = None
    trigger_type: str = "record_event"
    projectId: int | None = None
    config: dict | None = None

@dataclass
class UpdateWorkflowCommand:
    workflowId: int
    data: dict[str, Any]

@dataclass
class DeleteWorkflowCommand:
    workflowId: int

@dataclass
class CreateWebhookCommand:
    name: str
    url: str
    event_type: str
    projectId: int | None = None
    is_active: bool = True
