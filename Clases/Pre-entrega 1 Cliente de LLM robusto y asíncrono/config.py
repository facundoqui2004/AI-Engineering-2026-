from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from schema import LLM_Provider

class Setting(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    llm_provider: LLM_Provider = "anthropic"  # Cambiar a "openai" o "mock" según sea necesario)
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-6-luna"
    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = "claude-haiku-5-5"

settings=Setting()
