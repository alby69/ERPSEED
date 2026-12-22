# mypy: disable-error-code="assignment"
"""
Base adapter interface for LLM providers.
"""

from abc import ABC, abstractmethod


class ToolCall:
    """Rappresenta una chiamata a tool estratta dalla risposta LLM."""

    def __init__(self, name: str, arguments: dict, tool_id: str = None):
        self.name = name
        self.arguments = arguments
        self.tool_id = tool_id

    def __repr__(self):
        return f"ToolCall(name={self.name}, args={self.arguments})"


class LLMResponse:
    """Wrapper per la risposta LLM."""

    def __init__(
        self,
        content: str = None,
        tool_calls: list[ToolCall] = None,
        stop_reason: str = None,
        raw: dict = None,
    ):
        self.content = content
        self.tool_calls = tool_calls or []
        self.stop_reason = stop_reason
        self.raw = raw or {}

    @property
    def has_tool_calls(self) -> bool:
        return len(self.tool_calls) > 0


class LLMAdapter(ABC):
    """
    Interfaccia base per gli adapter LLM.
    Implementare questa classe per aggiungere nuovi provider.
    """

    @abstractmethod
    def chat(
        self,
        messages: list[dict],
        tools: list[dict] = None,
        model: str = None,
        temperature: float = 0.3,
        max_tokens: int = 2000,
        **kwargs,
    ) -> LLMResponse:
        """
        Invia un messaggio all'LLM.

        Args:
            messages: Lista di messaggi [{"role": "user", "content": "..."}]
            tools: Lista di definizioni tool
            model: Nome del modello (provider-specific)
            temperature: Temperatura per la generazione
            max_tokens: Token massimi nella risposta

        Returns:
            LLMResponse con contenuto e/o tool_calls
        """
        pass

    @abstractmethod
    def extract_tool_calls(self, response_data: dict) -> list[ToolCall]:
        """Estrae le chiamate tool dalla risposta del provider."""
        pass

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Nome del provider."""
        pass

    def format_tools(self, tools: list[dict]) -> list[dict]:
        """
        Formatta gli strumenti per questo provider.
        Override per provider-specific formatting.
        """
        return tools

    def parse_messages(self, messages: list[dict]) -> list[dict]:
        """
        Normalizza i messaggi per il provider.
        """
        return messages


class StreamingLLMAdapter(LLMAdapter):
    """
    Estende LLMAdapter per supportare streaming.
    """

    def stream_chat(
        self,
        messages: list[dict],
        tools: list[dict] = None,
        model: str = None,
        temperature: float = 0.3,
        max_tokens: int = 2000,

        **kwargs,
    ):
        """
        Versione streaming di chat.

        Args:
            on_chunk: Callback per ogni chunk ricevuto
        """
        raise NotImplementedError("Streaming not implemented for this provider")
