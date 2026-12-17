from anthropic import AsyncAnthropic
from anthropic.types import MessageParam
from base import BaseLLMClient
from config import settings
from schema import ChatMessage, GenerationParams, ModelResponse
from typing import AsyncGenerator


class AnthropicClient(BaseLLMClient):
    MIN_TEMPERATURE: float = 0.0
    MAX_TEMPERATURE: float = 1.0

    def __init__(self) -> None:
        api_key = settings.anthropic_api_key
        if api_key is None:
            raise ValueError("Anthropic API key is not configured")
        super().__init__(settings.anthropic_model)
        self.client = AsyncAnthropic(api_key=api_key.get_secret_value())

    def _to_anthropic_messages(self, chat_messages: list[ChatMessage]) -> list[MessageParam]:
        anthropic_messages: list[MessageParam] = []
        for m in chat_messages:
            if m.role == "user":
                anthropic_messages.append({"role": "user", "content": m.content})
            elif m.role == "assistant":
                anthropic_messages.append({"role": "assistant", "content": m.content})
        return anthropic_messages

    async def generate(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> ModelResponse:
        
        self._validate_messages(messages)
        self._validate_params(params)
        system, chat_messages = self.split_messages(messages)
        anthropic_messages = self._to_anthropic_messages(chat_messages)

        response = await self.client.messages.create(
            model=self.model,
            system=system,
            messages=anthropic_messages,
            max_tokens=params.max_tokens,
        )
        content = "".join(
            getattr(block, "text", "")
            for block in response.content
        )

        return ModelResponse(model=response.model, provider="anthropic", content=content)

    async def stream(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> AsyncGenerator[str, None]:
        self._validate_messages(messages)
        self._validate_params(params)
        system, chat_messages = self.split_messages(messages)
        anthropic_messages = self._to_anthropic_messages(chat_messages)

        async with self.client.messages.stream(
            model=self.model,
            system=system,
            messages=anthropic_messages,
            max_tokens=params.max_tokens,
        ) as stream:
            async for text in stream.text_stream:
                yield text