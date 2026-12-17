from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from src.config import settings

def obtener_modelo() -> BaseChatModel:
    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            raise ValueError("Falta configurar OPENAI_API_KEY en el .env")
        return ChatOpenAI(
            model=settings.model_name,
            temperature=settings.temperature,
            api_key=settings.openai_api_key.get_secret_value(),
            max_retries=3,
        )
    if settings.llm_provider == "anthropic":
        if not settings.anthropic_api_key:
            raise ValueError("Falta configurar ANTHROPIC_API_KEY en el .env")
        return ChatAnthropic(
            model=settings.model_name,
            temperature=settings.temperature,
            api_key=settings.anthropic_api_key.get_secret_value(),
            max_retries=3,
        )
    raise ValueError(f"Proveedor de LLM desconocido: {settings.llm_provider}")  
