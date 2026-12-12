from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

from config import settings


def crear_modelo(proveedor: str | None = None) -> BaseChatModel:
    proveedor_activo = proveedor or settings.llm_provider

    if proveedor_activo == "openai":
        return ChatOpenAI(
            model=settings.openai_model,
            temperature=settings.temperature,
            api_key=settings.openai_api_key,
            max_retries=3,
        )

    if proveedor_activo == "anthropic":
        return ChatAnthropic(
            model=settings.anthropic_model,
            temperature=settings.temperature,
            api_key=settings.anthropic_api_key,
            max_retries=3,
        )

    raise ValueError(f"Proveedor de LLM no soportado: {proveedor_activo}")