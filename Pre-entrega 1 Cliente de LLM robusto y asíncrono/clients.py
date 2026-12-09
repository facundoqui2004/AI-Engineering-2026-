# Aca voy a definir a los clientes de LLM que voy a usar para hacer las consultas asincronas y robustas
from enum import Enum
from abc import ABC, abstractmethod
from pydantic import BaseModel, SecretStr
from typing import Optional, AsyncGenerator
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
from schemas import ChatMessage, ModelResponse

class Provider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"

class LLMConfig(BaseModel):
    #Defino las api keys y los modelos que voy a usar para cada proveedor de LLM
    openai_api_key: Optional[SecretStr] = None
    anthropic_api_key: Optional[SecretStr] = None
    #Modelos que voy a usar para cada proveedor de LLM
    openai_model: str = "gpt-4o-mini"
    anthropic_model: str = "claude-haiku-5-5"

    #Obtenemos la api key del proveedor que le pasamos como parametro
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
    async def generate(self, messages: list[ChatMessage]) -> ModelResponse:
        """Genera una respuesta del modelo LLM basado en los mensajes de entrada."""
        pass
    @abstractmethod
    async def stream(self, messages: list[ChatMessage]) -> AsyncGenerator[str, None]:
        """Genera una respuesta del modelo LLM en streaming basado en los mensajes de entrada."""
        pass

class AnthropicClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str = "claude-haiku-5-5"):
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model

    async def generate(self, messages: list[ChatMessage]) -> ModelResponse:
        system_prompt = ""
        anthropic_messages = []
        for msg in messages:
            if msg.role == "system":
                system_prompt += msg.content + "\n"
            else:
                anthropic_messages.append({"role": msg.role, "content": msg.content})


        ##Llamada al metodo de antrhopic para generar la respuesta del modelo
        response = await self.client.messages.create(
            model = self.model,
            max_tokens = 1024,
            system=system_prompt,
            messages=anthropic_messages
        )
        ## Extraccion del texto en formato real de antropic
        return ModelResponse(
            content=response.content[0].text,
            model=self.model,
            provider=Provider.ANTHROPIC
        )

    async def stream(self, messages: list[ChatMessage]) -> AsyncGenerator[str, None]:
        system_prompt = ""
        anthropic_messages = []

        for msg in messages:
            if msg.role == "system":
                system_prompt = msg.content
            else:
                anthropic_messages.append({
                    "role": msg.role,
                    "content": msg.content,
                })

        async with self.client.messages.stream(
            model=self.model,
            max_tokens=1024,
            system=system_prompt,
            messages=anthropic_messages,
        ) as stream:
            async for text in stream.text_stream:
                yield text

class OpenAIClient(BaseLLMClient):
    def __init__(self, api_key: str, model : str = "gpt-4o-mini"):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
    async def generate(self, messages:list[ChatMessage]) -> ModelResponse:
        openai_messages = [{
            "role": msg.role,
            "content": msg.content
        } for msg in messages]

        reponse = await self.client.chat.completions.create(
            model = self.model,
            messages=openai_messages
        )

        return ModelResponse(
            content=reponse.choices[0].message.content or "",
            model=self.model,
            provider=Provider.OPENAI
        )
    async def stream(self, messages: list[ChatMessage]) -> AsyncGenerator[str, None]:
        openai_messages = [{
            "role": msg.role,
            "content": msg.content
        } for msg in messages]

        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=openai_messages,
            stream=True,
        )
        async for chunk in stream:
            # Algunos chunks (como el primero o el último) vienen sin texto (None)
            content = chunk.choices[0].delta.content
            if content:
                yield content

