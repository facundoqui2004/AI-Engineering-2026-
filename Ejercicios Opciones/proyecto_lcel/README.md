# Proyecto LCEL Asíncrono

Implementación modular y asíncrona de cadenas con **LCEL (LangChain Expression Language)** que permite alternar entre modelos de **OpenAI** y **Anthropic** usando el operador pipe (`prompt | model | StrOutputParser()`).

## Estructura del proyecto

```text
proyecto_lcel/
├── .env                  # Variables de entorno y API keys (ignorado por Git)
├── .env.example          # Plantilla de variables de entorno
├── .gitignore            # Archivos excluidos del control de versiones
├── requirements.txt      # Dependencias pineadas del proyecto
├── schema.py             # Tipos compartidos (LLM_Provider)
├── config.py             # Carga de configuración con pydantic-settings
├── fabrica.py            # Factory de modelos (ChatOpenAI / ChatAnthropic) con max_retries=3
├── prompts.py            # Templates de chat (ChatPromptTemplate) y selector obtener_prompt()
├── chains.py             # Ensamblaje LCEL: prompt | model | StrOutputParser()
├── main.py               # Punto de entrada asíncrono con asyncio.run(main())
└── tests/
    └── test_chains.py    # Pruebas unitarias de prompts, factory y cadenas LCEL
```

## Requisitos previos

- Python 3.11+
- API key de OpenAI y/o Anthropic

## Instalación

1. Crear y activar el entorno virtual (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Instalar las dependencias:

```powershell
pip install -r requirements.txt
```

## Configuración

Copiá `.env.example` a `.env` y completá tus credenciales y modelos:

```powershell
Copy-Item .env.example .env
```

Contenido de referencia de `.env`:

```env
LLM_PROVIDER="openai"
OPENAI_API_KEY="tu-api-key-de-openai"
OPENAI_MODEL="gpt-6-luna"
ANTHROPIC_API_KEY="tu-api-key-de-anthropic"
ANTHROPIC_MODEL="claude-haiku-5-5"
TEMPERATURE=1.0
```

> **Nota:** Algunos modelos de OpenAI solo aceptan `TEMPERATURE=1.0` (valor por defecto).

## Ejecución

Con el entorno virtual activado:

```powershell
python main.py
```

El script ejecuta dos cadenas asíncronas encadenadas mediante `await chain.ainvoke(...)`:

1. **`respuesta`**: recibe `nivel` y `pregunta`, y devuelve una respuesta técnica en texto plano.
2. **`resumen`**: recibe `formato` y `texto` (la salida del paso anterior), y devuelve un resumen en el formato indicado.

## Pruebas

Para ejecutar la suite de pruebas (sin consumir llamadas reales a las APIs):

```powershell
python -m unittest discover -s tests -v
```

## Cambiar de proveedor

Podés cambiar el proveedor de dos formas:

- **Por defecto:** modificando `LLM_PROVIDER` en `.env` (`"openai"` o `"anthropic"`).
- **Por cadena:** pasando el argumento `proveedor` a `build_chain`:

```python
chain = build_chain("respuesta", proveedor="anthropic")
```
