# Cliente LLM Asíncrono

Cliente asíncrono unificado para interactuar con **OpenAI**, **Anthropic** o un proveedor **Mock**, con validación mediante Pydantic, streaming y reintentos automáticos ante errores temporales.

## Requisitos

- Python 3.10 o superior

## Instalación

1. Crear y activar un entorno virtual:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Instalar las dependencias:

```powershell
pip install -r requirements.txt
```

## Configuración

Crear un archivo `.env` en la raíz del proyecto:

```env
LLM_PROVIDER="mock"
OPENAI_API_KEY="tu-api-key-de-openai"
OPENAI_MODEL="gpt-6-luna"
ANTHROPIC_API_KEY="tu-api-key-de-anthropic"
ANTHROPIC_MODEL="claude-haiku-5-5"
```

Valores válidos para `LLM_PROVIDER`:
- `mock`: no requiere API key (ideal para pruebas).
- `openai`: requiere `OPENAI_API_KEY`.
- `anthropic`: requiere `ANTHROPIC_API_KEY`.

## Ejecución

```powershell
python main.py
```

El script ejecuta primero una generación completa con reintentos y luego la respuesta en modo streaming.
