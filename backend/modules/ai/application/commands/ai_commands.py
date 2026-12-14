from dataclasses import dataclass


@dataclass
class GenerateConfigCommand:
    user_request: str
    projectId: int
    userId: int | None = None
    apply_directly: bool = False

@dataclass
class SaveConversationCommand:
    projectId: int
    userId: int
    user_message: str
    ai_response: str
    was_successful: bool = False
    user_correction: str | None = None
    action_taken: str | None = None
