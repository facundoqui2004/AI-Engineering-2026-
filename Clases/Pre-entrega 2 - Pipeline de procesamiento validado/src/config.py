
from typing import Literal
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    llm_provider: Literal["openai", "anthropic"] = "anthropic"
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-6-luna"
    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = "claude-haiku-5-5"

    temperature: float = 1
    @property
    def model_name(self) -> str:
        return self.openai_model if self.llm_provider == "openai" else self.anthropic_model

settings = Settings()