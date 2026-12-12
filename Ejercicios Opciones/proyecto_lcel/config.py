from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from schema import LLM_Provider

class Setting(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    #Configuracion de los proveedores de LLM
    llm_provider : LLM_Provider = "anthropic"  # Valor por defecto, puede ser cambiado a "cohere" o "anthropic"
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-6-luna"
    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = "claude-haiku-5-5"
    temperature: float = 1.0

# Para que cuando se importe el módulo, se cree una instancia de la clase Setting y se carguen las variables de entorno automáticamente.
settings = Setting()
