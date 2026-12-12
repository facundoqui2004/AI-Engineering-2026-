from anthropic import AsyncAnthropic
from anthropic.types import MessageParam 
from base import BaseLLMClient
from config import settings
from schema import ChatMessage, GenerationParams, ModelResponse
from typing import AsyncGenerator

class AnthropicClient(BaseLLMClient):
    MIN_TEMPERATURA: float = 0.0
    MAX_TEMPERATURA: float = 1.0

    def __init__(self) -> None:
        api_key = settings.antrhropic_api_key
        if api_key is None:
            raise ValueError("La clave API de Anthropic no está configurada.")
        super().__init__(settings.antrophic_model)
        self.client = AsyncAnthropic(api_key=api_key.get_secret_value())

    def _to_anthropic_messages(self, chat_mesages: list[ChatMessage]) -> list[MessageParam]:
        anthropic_messages: list[MessageParam] = []
        for message in chat_mesages:
            if message.role == "user":
                anthropic_messages.append(MessageParam(role="user", content=message.content))
            elif message.role == "assistant":
                anthropic_messages.append(MessageParam(role="assistant", content=message.content))
        return anthropic_messages

    async def generate(self, messages: list[ChatMessage], params: GenerationParams) -> ModelResponse:
        self._validate_messages(messages)
        self._validate_params(params)
        system, chat_messages = self.split_messages(messages, params)
        anthropic_messages = self._to_anthropic_messages(messages)
        response = await self.client.completions.create(
            model=self.model,
            system=system,
            messages=anthropic_messages,
            max_tokens_to_sample=params.max_tokens,
        )
        return ModelResponse(
            model=response.model,
            provider="anthropic",
            content=response.completion
        )
    
    async def stream(self, messages: list[ChatMessage], params: GenerationParams) -> AsyncGenerator[ModelResponse, None]:
        self._validate_messages(messages)
        self._validate_params(params)
        system, chat_messages = self.split_messages(messages, params)
        anthropic_messages = self._to_anthropic_messages(messages)
        async for response in self.client.completions.stream(
            model=self.model,
            system=system,
            messages=anthropic_messages,
            max_tokens_to_sample=params.max_tokens,
        ):
            yield ModelResponse(
                model=response.model,
                provider="anthropic",
                content=response.completion
            )