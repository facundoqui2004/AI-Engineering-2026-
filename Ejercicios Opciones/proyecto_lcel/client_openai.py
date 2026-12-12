from typing import AsyncGenerator
from openai import AsyncOpenAI, omit
from openai.types.chat import ChatCompletionMessageParam
from base import BaseLLMClient
from config import settings
from schema import ChatMessage, GenerationParams, ModelResponse


class OpenAIClient(BaseLLMClient):
    MIN_TEMPERATURE: float = 0.0
    MAX_TEMPERATURE: float = 2.0

    def __init__(self) -> None:
        super().__init__(settings.openai_model)
        api_key = settings.openai_api_key
        if api_key is None:
            raise ValueError("OpenAI API key is not configured")
        self.client = AsyncOpenAI(api_key=api_key.get_secret_value())

    def _to_openai_messages(
        self, system: str, chat_messages: list[ChatMessage]
    ) -> list[ChatCompletionMessageParam]:
        openai_messages: list[ChatCompletionMessageParam] = []
        if system:
            openai_messages.append({"role": "system", "content": system})
        for m in chat_messages:
            if m.role == "user":
                openai_messages.append({"role": "user", "content": m.content})
            elif m.role == "assistant":
                openai_messages.append({"role": "assistant", "content": m.content})
        return openai_messages

    async def generate(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> ModelResponse:
        self._validate_messages(messages)
        self._validate_params(params)
        system, chat_messages = self.split_messages(messages)
        openai_messages = self._to_openai_messages(system, chat_messages)

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=openai_messages,
            max_completion_tokens=params.max_tokens,
            temperature=params.temperature if params.temperature is not None else omit,
        )
        content = response.choices[0].message.content or ""

        return ModelResponse(model=response.model, provider="openai", content=content)

    async def stream(
        self, messages: list[ChatMessage], params: GenerationParams
    ) -> AsyncGenerator[str, None]:
        self._validate_messages(messages)
        self._validate_params(params)
        system, chat_messages = self.split_messages(messages)
        openai_messages = self._to_openai_messages(system, chat_messages)

        async with self.client.chat.completions.stream(
            model=self.model,
            messages=openai_messages,
            max_completion_tokens=params.max_tokens,
            temperature=params.temperature if params.temperature is not None else omit,
        ) as stream:
            async for event in stream:
                if event.type == "content.delta":
                    yield event.delta
                    