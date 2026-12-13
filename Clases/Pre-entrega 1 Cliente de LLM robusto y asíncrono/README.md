# Cliente LLM Asíncrono

Cliente asíncrono unificado para interactuar con **OpenAI**, **Anthropic** o un proveedor **Mock**, con validación mediante Pydantic, streaming y reintentos automáticos ante errores temporales.

## Requisitos

- Python 3.10 o superior

## Instalación

1. Crear y activar un entorno virtual:

```powershell
python -m venv .venv

 Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser     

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

## Comandos  adicionales
### Comparar la respuesta entre los tres LLM_PROVIDER´s
```powershell
python main.py --comparar
```

### Comando para incorporar la temperatura deseada

```powershell
python main.py --temperature (valor tipo float)
```

Ademas por la ifnormacion que consulte sobre la temperatura.

En la API de Anthropic (en las versiones que soportan este parámetro, como la versión heredada 2023-06-01), los valores aceptados para temperature van de 0.0 a 1.0, con un valor por defecto de 1.0.

A diferencia de openai, que en la API de OpenAI, los valores aceptados para temperature van de 0.0 a 2.0, con un valor por defecto de 1.0.
