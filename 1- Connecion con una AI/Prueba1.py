import asyncio
import os
from abc import ABC, abstractmethod
from enum import Enum
from pydantic import BaseModel, SecretStr
from typing import Optional
from openai import AsyncOpenAI
#from anthropic import AsyncAnthropic
#from dotenv import load_dotenv
from google import genai

class Provider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"

class LLMConfig(BaseModel):
    """Configuración de proveedores y modelos de los servicios LLM."""

    openai_api_key: Optional[SecretStr] = None
    anthropic_api_key: Optional[SecretStr] = None
    gemini_api_key: Optional[SecretStr] = None
    openai_model: str = "gpt-4o-mini"
    anthropic_model: str = "claude-3-5-sonnet-latest"
    gemini_model: str = "gemini-pro"

    def get_key_for(self, provider: Provider) -> str:
        if provider == Provider.OPENAI:
            if not self.openai_api_key:
                raise ValueError("Falta configurar openai_api_key en LLMConfig.")
            return self.openai_api_key.get_secret_value()
        
        if provider == Provider.GEMINI:
            if not self.gemini_api_key:
                raise ValueError("Falta configurar gemini_api_key en LLMConfig.")
            return self.gemini_api_key.get_secret_value()

        if provider == Provider.ANTHROPIC:
            if not self.anthropic_api_key:
                raise ValueError("Falta configurar anthropic_api_key en LLMConfig.")
            return self.anthropic_api_key.get_secret_value()
        
        raise ValueError(f"Proveedor no soportado: {provider}")
    pass

class BaseLLMClient(ABC):
    @abstractmethod
    async def chat(self, prompt: str) -> str:
        pass

# TODO: Implementa OpenAIClient y AnthropicClient heredando de BaseLLMClient
class OpenAIClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def chat(self, prompt: str) -> str:
        response = await self.client.chat.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message["content"]

class AnthropicClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str = "claude-v1"):
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model

    async def chat(self, prompt: str) -> str:
        response = await self.client.completions.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text
class GeminiClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str = "gemini-pro"):
        self.client = genai.Client(api_key=api_key)
        self.model = model

    async def chat(self, prompt: str) -> str:
        response = await self.client.completions.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text


class LLMFactory:
    @staticmethod
    def create_client(provider: Provider, config: LLMConfig) -> BaseLLMClient:
        # TODO: Implementa la lógica de selección de cliente
        api_key = config.get_key_for(provider)
        if provider == Provider.OPENAI:
            return OpenAIClient(api_key, config.openai_model)
        elif provider == Provider.ANTHROPIC:
            return AnthropicClient(api_key, config.anthropic_model)
        elif provider == Provider.GEMINI:
            return GeminiClient(api_key, config.gemini_model)
        else:
            raise ValueError(f"Proveedor no soportado: {provider}")
        pass

async def main():
    # TODO: Instancia la configuración y crea un cliente usando el Factory
    config = LLMConfig(
        openai_api_key=SecretStr("OPENAI_API_KEY"),
        anthropic_api_key=SecretStr("ANTHROPIC_API_KEY"),
        gemini_api_key=SecretStr("GEMINI_API_KEY"),
    )
    client = LLMFactory.create_client(Provider.GEMINI, config)
    respuesta = await client.chat("Hola, respondé en una sola oración.")
    print(respuesta)
    pass

if __name__ == "__main__":
    asyncio.run(main())
