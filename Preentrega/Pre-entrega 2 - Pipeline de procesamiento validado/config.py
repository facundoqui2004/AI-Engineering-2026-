"""Lee el .env y expone `settings`: proveedor (openai, anthropic o mock), keys y modelos.

Está al principio del flujo: texto → prompt → modelo → AnalisisTecnico.
Las keys se leen como SecretStr: se usan, pero no se muestran en logs ni prints (como un password en TS).
"""

# Literal: el campo solo acepta uno de los textos permitidos (como z.enum en Zod).
from typing import Literal
from pydantic import SecretStr
# BaseSettings: lee las variables del .env y las valida como campos de esta clase.
from pydantic_settings import BaseSettings, SettingsConfigDict


# 1) CONFIGURACIÓN: una variable por cada dato del .env (el nombre no distingue mayúsculas).
class Settings(BaseSettings):
    """Configuración leída del .env: proveedor, keys, modelos y temperatura."""
    # model_config: le dice a Pydantic que lea el archivo .env y lo interprete como UTF-8.
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Proveedor elegido. "mock" es el modo falso para probar sin gastar tokens.
    llm_provider: Literal["openai", "anthropic", "mock"] = "anthropic"
    # Keys como SecretStr (ocultas en prints/logs). Pueden no estar si no se usa ese proveedor.
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-6-luna"
    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = "claude-haiku-5-5"

    # 0 = respuestas más deterministas: para extraer datos estructurados conviene menos invento.
    temperature: float = 0

    # Nombre del modelo del proveedor activo (evita repetir el if en chain.py).
    @property
    def model_name(self) -> str:
        """Devuelve el modelo configurado para el proveedor elegido."""
        return self.openai_model if self.llm_provider == "openai" else self.anthropic_model


# 2) INSTANCIA: se crea al importar. Si el .env tiene un valor inválido, avisa claro y no tira stacktrace.
try:
    settings = Settings()
except Exception as error:
    raise SystemExit(f"Error en el .env: {error}")
