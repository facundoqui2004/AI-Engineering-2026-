import asyncio
import os
from dotenv import load_dotenv
from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional
from pydantic import BaseModel, SecretStr
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic


class Provider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


class LLMConfig(BaseModel):
    openai_api_key: Optional[SecretStr] = None
    anthropic_api_key: Optional[SecretStr] = None
    openai_model: str = "gpt-4o-mini"
    anthropic_model: str = "claude-3-5-sonnet-latest"

    def get_key_for(self, provider: Provider) -> str:
        if provider == Provider.OPENAI:
            if not self.openai_api_key:
                raise ValueError("Falta configurar openai_api_key en LLMConfig.")
            return self.openai_api_key.get_secret_value()

        if provider == Provider.ANTHROPIC:
            if not self.anthropic_api_key:
                raise ValueError("Falta configurar anthropic_api_key en LLMConfig.")
            return self.anthropic_api_key.get_secret_value()

        raise ValueError(f"Proveedor no soportado: {provider}")


class BaseLLMClient(ABC):
    @abstractmethod
    async def chat(self, prompt: str) -> str:
        pass


class OpenAIClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def chat(self, prompt: str) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content or ""


class AnthropicClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str):
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model

    async def chat(self, prompt: str) -> str:
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text


class LLMFactory:
    @staticmethod
    def create_client(provider: Provider, config: LLMConfig) -> BaseLLMClient:
        api_key = config.get_key_for(provider)

        if provider == Provider.OPENAI:
            return OpenAIClient(api_key=api_key, model=config.openai_model)
        elif provider == Provider.ANTHROPIC:
            return AnthropicClient(api_key=api_key, model=config.anthropic_model)
        else:
            raise ValueError(f"Proveedor no reconocido: {provider}")


async def main():
    config = LLMConfig(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
    )

    client = LLMFactory.create_client(Provider.GEMINI, config)
    respuesta = await client.chat("Hola, respondé en una sola oración.")
    print(respuesta)


if __name__ == "__main__":
    asyncio.run(main())