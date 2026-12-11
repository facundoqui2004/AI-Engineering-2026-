from base import BaseLLMClient
from schema import ChatMessage, GenerationParams, ModelResponse
from typing import AsyncGenerator
import asyncio


class MockClient(BaseLLMClient):
    RESPUESTA_MOCK = "La entropía (simbolizada con la letra S) es una magnitud física que mide el grado de desorden o aleatoriedad de un sistema y la cantidad de energía que no puede utilizarse para realizar un trabajo útil."

    def __init__(self) -> None:
        super().__init__("mock")

    async def generate(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> ModelResponse:
        self._validate_messages(messages)
        self._validate_params(params)
        await asyncio.sleep(0.5)  # Simula un retraso en la generación
        return ModelResponse(model="mock",provider="mock", content=self.RESPUESTA_MOCK)

    async def stream(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> AsyncGenerator[str, None]:
        self._validate_messages(messages)
        self._validate_params(params)
        for palabra in self.RESPUESTA_MOCK.split():
            await asyncio.sleep(0.1)  # Simula un retraso en la transmisión de cada palabra
            yield palabra + " " # Se va entregando por parte
            