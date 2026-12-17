# Pipeline de procesamiento validado
Siguiendo lo realizado dentro de la clase 2 implemente modelos con opencode, aunque se complejizo un poco, me parece dificil realizar la definicion de agentes.md

Pipeline en Python que analiza un texto técnico (por ejemplo, un log de error) con un modelo de lenguaje y
devuelve un resultado validado con Pydantic.

El flujo es:

```text
texto → prompt → modelo → AnalisisTecnico
```

- El prompt pide un análisis técnico y el modelo completa el formulario `AnalisisTecnico` (tecnologías,
  nivel de criticidad, resumen, puntos clave y ejemplo práctico).
- Si el modelo completa mal el formulario, la cadena reintenta hasta 3 veces.
- La función `process_text` es async, deja logs de éxito y de error y devuelve `None` si algo falla (no rompe
  el programa).
- Se puede usar con OpenAI, Anthropic o en modo `mock` para probar sin gastar tokens.

## Requisitos

- Python 3.10 o superior.

## Instalación

1. Crear y activar un entorno virtual (PowerShell):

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

Variables del `.env`:

| Variable | Para qué sirve | Valor por defecto |
|---|---|---|
| `LLM_PROVIDER` | Proveedor a usar: `mock`, `openai` o `anthropic` | `anthropic` |
| `OPENAI_API_KEY` | API key de OpenAI (obligatoria si `LLM_PROVIDER=openai`) | — |
| `OPENAI_MODEL` | Modelo de OpenAI | `gpt-6-luna` |
| `ANTHROPIC_API_KEY` | API key de Anthropic (obligatoria si `LLM_PROVIDER=anthropic`) | — |
| `ANTHROPIC_MODEL` | Modelo de Anthropic | `claude-haiku-5-5` |
| `TEMPERATURE` | Temperatura del modelo (0 = más determinista) | `0` |

Con `LLM_PROVIDER="mock"` no hace falta ninguna API key ni conexión a internet.

## Ejecución

```powershell
python main.py
```

Ejemplo de salida con `LLM_PROVIDER="mock"`:

```text
INFO: Análisis completado con éxito: Redis no responde porque se llenó la memoria del servidor.
{
  "tecnologias": [
    "Redis"
  ],
  "nivel_de_criticidad": "alto",
  "resumen": "Redis no responde porque se llenó la memoria del servidor.",
  "puntos_clave": [
    "La memoria está llena",
    "El servicio quedó caído"
  ],
  "ejemplo_practico": "Revisar maxmemory en redis.conf y borrar claves viejas."
}
```

## Tests

```powershell
python -m pytest -v
```

Los tests usan modelos falsos (`ModeloFalsoPrueba` y `LLM_PROVIDER=mock`), así que no gastan tokens.
