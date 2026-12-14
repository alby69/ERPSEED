"""
Command Base Classes - Base classes for all commands in the system.

A Command represents an intention to perform an action. Commands are
immutable and contain all data needed to execute an action.
"""
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional


@dataclass
class Command:
    """Base class for all commands."""

    command_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    tenant_id: int | None = None
    userId: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert command to dictionary."""
        return {
            "command_id": self.command_id,
            "timestamp": self.timestamp.isoformat(),
            "tenant_id": self.tenant_id,
            "userId": self.userId,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Command":
        """Create a command from a dictionary.

        Args:
            data: Dictionary containing command data.

        Returns:
            A new Command instance populated with the provided data.
        """
        kwargs = {
            "command_id": data.get("command_id", str(uuid.uuid4())),
            "timestamp": data.get("timestamp", datetime.utcnow()),
            "tenant_id": data.get("tenant_id"),
            "userId": data.get("userId"),
            "metadata": data.get("metadata", {}),
        }
        return cls(**kwargs)


@dataclass
class CreateCommand(Command):
    """Base class for create commands."""
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class UpdateCommand(Command):
    """Base class for update commands."""
    entity_id: int = 0
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class DeleteCommand(Command):
    """Base class for delete commands."""
    entity_id: int = 0


@dataclass
class QueryCommand(Command):
    """Base class for query commands."""
    filters: dict[str, Any] = field(default_factory=dict)
    pagination: dict[str, Any] = field(default_factory=dict)
    sorting: dict[str, Any] = field(default_factory=dict)
