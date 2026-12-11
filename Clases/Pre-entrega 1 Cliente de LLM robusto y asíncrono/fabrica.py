
import asyncio
import anthropic
import openai
from schema import ChatMessage, GenerationParams, LLM_Provider
from base import BaseLLMClient
from config import settings
from clien_anthropic import AnthropicClient
from client_openai import OpenAIClient
from cliente_mock import MockClient

ERRORES_TEMPORALES = tuple(
    clase
    for clase in (
        getattr(openai, "APIConnectionError", None),
        getattr(openai, "APITimeoutError", None),
        getattr(openai, "RateLimitError", None),
        getattr(openai, "InternalServerError", None),
        getattr(anthropic, "APIConnectionError", None),
        getattr(anthropic, "APITimeoutError", None),
        getattr(anthropic, "RateLimitError", None),
        getattr(anthropic, "InternalServerError", None),
    )
    if isinstance(clase, type) and issubclass(clase, BaseException)
)

def crear_cliente(proveedor: LLM_Provider | None = None) -> BaseLLMClient:
    proveedor = proveedor or settings.llm_provider

    if proveedor == "openai":
        return OpenAIClient()
    elif proveedor == "anthropic": 
        return AnthropicClient()
    if proveedor == "mock":
        return MockClient()

    raise ValueError(f"Proveedor de LLM desconocido: {proveedor}")

async def generar_con_reintentos(
    cliente: BaseLLMClient,
    messages: list[ChatMessage],
    params: GenerationParams,
    intentos: int = 3,
):
    for intento in range(intentos):
        try:
            return await cliente.generate(messages, params)
        except ERRORES_TEMPORALES as error:
            print(f"Error temporal: {error}. Reintentando ({intento + 1}/{intentos})...")
            if intento < intentos - 1:
                await asyncio.sleep(2 ** intento)
        except (openai.AuthenticationError, anthropic.AuthenticationError):
            print("Error de autenticación: revisa tu API key en el archivo .env.")
            return None
        except (openai.APIError, anthropic.APIError) as error:
            print(f"Error de API (no recuperable): {error}")
            return None
    print("Se agotaron los reintentos.")
    return None