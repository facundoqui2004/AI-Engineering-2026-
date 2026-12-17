from typing import AsyncGenerator

from schema import ChatMessage, GenerationParams, ModelResponse
from abc import ABC, abstractmethod


class BaseLLMClient(ABC):
    MIN_TEMPERATURE: float = 0.0
    MAX_TEMPERATURE: float = 2.0

    def __init__(self, model:str) -> None:
        self.model = model
    
    def _ensure_model(self, messages:list[ChatMessage]) -> None:
        if not messages:
            raise ValueError("La lista de mensajes no puede estar vacía")

    def _validate_messages(self, messages: list[ChatMessage]) -> None:
        if not messages:
            raise ValueError("La lista de mensajes no puede estar vacía")
        if not any(m.role != "system" for m in messages):
            raise ValueError("Debe incluir al menos un mensaje de usuario o asistente")

    def _validate_params(self, params: GenerationParams) -> None:
        if params.temperature is not None and not (
            self.MIN_TEMPERATURE <= params.temperature <= self.MAX_TEMPERATURE
        ):
            raise ValueError(
                f"La temperatura para {self.__class__.__name__} debe estar entre "
                f"{self.MIN_TEMPERATURE} y {self.MAX_TEMPERATURE} "
                f"(recibido: {params.temperature})"
            )

    def split_messages(self, messages: list[ChatMessage]) -> tuple[str, list[ChatMessage]]:
        system_parts = [m.content for m in messages if m.role == "system"]
        chat_messages = [m for m in messages if m.role != "system"]
        return "\n".join(system_parts), chat_messages
    
    @abstractmethod
    async def generate(self, messages:list[ChatMessage], params:GenerationParams) -> ModelResponse:
        pass

    @abstractmethod
    async def stream(self, messages:list[ChatMessage], params:GenerationParams) -> AsyncGenerator[str, None]:
        pass


