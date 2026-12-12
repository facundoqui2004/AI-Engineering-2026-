from typing import AsyncGenerator

from schema import ChatMessage, GenerationParams, ModelResponse
from abc import ABC, abstractmethod

class BaseLLMClient(ABC):
    MIN_TEMPERATURA: float = 0.0
    MAX_TEMPERATURA: float = 2.0

    def __init__(self, model:str) -> None:
        self.model = model

    def _ensure_model(self, messages:list[ChatMessage]) -> None:
        if not messages:
            raise ValueError("La lista de mensajes no puede estar vacía.")

    def _validate_messages(self, messages:list[ChatMessage]) -> None:
        if not messages:
            raise ValueError("La lista de mensajes no puede estar vacía.")
        if not any(m.role != "system" for m in messages):
            raise ValueError("Debe haber al menos un mensaje de rol 'user' o 'assistant'.")

    def _validate_params(self, params: GenerationParams) -> None:
        if params.temperature is not None and not (
            self.MIN_TEMPERATURA <= params.temperature <= self.MAX_TEMPERATURA):
            raise ValueError(f"La temperatura debe estar entre {self.MIN_TEMPERATURA} y {self.MAX_TEMPERATURA}.")
        if params.max_tokens <= 0:
            raise ValueError("El número máximo de tokens debe ser mayor que cero.")

    def split_messages(self, messages:list[ChatMessage], params:GenerationParams) -> list[list[ChatMessage]]:
        system_parts = [m.content for m in messages if m.role == "system"]
        chat_messages = [m for m in messages if m.role != "system"]
        return "\n".join(system_parts), chat_messages

    @abstractmethod
    async def generate(self, messages:list[ChatMessage], params:GenerationParams) -> ModelResponse:
        """Genera una respuesta del modelo LLM basado en los mensajes y parámetros proporcionados."""
        pass    
    @abstractmethod
    async def stream(self, messages:list[ChatMessage], params:GenerationParams) -> AsyncGenerator[ModelResponse, None]:
        """Genera una respuesta del modelo LLM en streaming basado en los mensajes y parámetros proporcionados."""
        pass