# spec-09 · El README

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 9 · **Archivos que toca:** `README.md` · **Requisitos de SPEC.md:** R10, R9

## Qué hace hoy este código

`README.md` todavía describe la **pre-entrega 1**: un "Cliente LLM Asíncrono" con streaming, `--comparar` y
`--temperature`. Además instala con `requirements.txt` (el archivo real se llama `requeriments.txt`) y no
muestra ningún ejemplo del JSON que imprime `main.py`. Sus 68 líneas no coinciden con el pipeline actual.

## Comprobación hecha (no supuesta)

- `python main.py` con `LLM_PROVIDER=mock` (verificado en el paso 7) muestra este log y este JSON:

```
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

- `requirements.txt` no existe en la raíz; el archivo real es `requeriments.txt`.
- `main.py:1-35` no lee argumentos de línea de comandos: `--comparar` y `--temperature` no hacen nada
  (aunque el script no falle, el README promete cosas que no existen).
- `src/config.py:19-27` muestra las variables reales del `.env` y sus valores por defecto
  (`LLM_PROVIDER` por defecto es `anthropic`, `TEMPERATURE` por defecto es `0`).

## Hallazgos

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🔴 Rompe | `README.md:1-3` | Título y descripción de la pre-entrega 1 ("Cliente LLM Asíncrono", streaming) | R10: el README tiene que describir este proyecto (texto → prompt → modelo → `RespuestaTecnica`) |
| 2 | 🔴 Rompe | `README.md:24` | Instala con `pip install -r requirements.txt` | Ese archivo no existe (es `requeriments.txt`); en una carpeta nueva el paso de instalación falla |
| 3 | 🔴 Rompe | `README.md:44-50` | La sección de ejecución dice "streaming" y no trae ejemplo de salida JSON | R10 pide un ejemplo de salida JSON y `main.py` ya no hace streaming |
| 4 | 🔴 Rompe | `README.md:52-68` | Documenta `--comparar`, `--temperature` y una nota de temperatura de las APIs | Esos comandos no existen en `main.py`; el README manda a hacer cosas que no funcionan |
| 5 | 🟡 Mejora | `README.md:31-42` | El ejemplo del `.env` no dice cuáles variables son obligatorias, sus defaults ni `TEMPERATURE` | SPEC R10 pide las variables del `.env`; conviene una tabla corta con defaults (`LLM_PROVIDER` = `anthropic`, `TEMPERATURE` = `0`) |
| 6 | 🟡 Mejora | `README.md:1-68` | No hay sección de tests | El paso 8 agrega `python -m pytest -v`; el README tiene que decir cómo correrlos sin gastar tokens |
| 7 | 🟡 Mejora | `README.md:11-19` | El bloque de instalación tiene espacios raros y un `Set-ExecutionPolicy` suelto | Dificulta seguir los pasos en una carpeta nueva; mejor crear el venv, activarlo e instalar |
| 8 | ⚪ Opcional | `README.md:64-68` | Explicación larga de `temperature` de OpenAI y Anthropic | Se elimina junto con `--temperature`; el proyecto ya fija `TEMPERATURE` por `.env` |

## Cambios propuestos

**Obligatorio (hallazgos 1, 2, 3 y 4):** reemplazar el contenido de la pre-entrega 1 por el del pipeline
actual, usar `requeriments.txt`, mostrar cómo ejecutar `python main.py` con el ejemplo JSON real y borrar los
comandos que no existen. **Mejoras (hallazgos 5, 6 y 7):** tabla de variables del `.env`, sección de tests y
pasos de instalación más limpios. El hallazgo 8 se resuelve al borrar la sección vieja.

`README.md` se reemplaza entero porque todo su contenido habla de la pre-entrega 1. Queda así:

````markdown
# Pipeline de procesamiento validado

Pipeline en Python que analiza un texto técnico (por ejemplo, un log de error) con un modelo de lenguaje y
devuelve un resultado validado con Pydantic.

El flujo es:

```text
texto → prompt → modelo → RespuestaTecnica
```

- El prompt pide un análisis técnico y el modelo completa el formulario `RespuestaTecnica` (tecnologías,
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
pip install -r requeriments.txt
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
````

**Por qué:** el README describe la entrega anterior, manda a instalar un archivo que no existe y no muestra
el JSON de salida.
**Para qué:** que una persona pueda clonar el proyecto, instalarlo, configurarlo y ejecutarlo siguiendo el
README sin adivinar nada (R10).

## Lo que NO se toca en este paso

- **No se toca** ninguna archivo de `src/`, `main.py`, `tests/`, `pytest.ini`, `requeriments.txt`,
  `.gitignore`, `.env` ni `.venv/`.
- **No se renombra** `requeriments.txt` a `requirements.txt`: la decisión del autor (INFORME 33) sigue
  pendiente; el README usa el nombre real del repo.
- **No se agregan** secciones sobre `--comparar`, `--temperature` ni streaming porque esa funcionalidad no
  existe en el código.
- **No se cambian** los nombres reales del código que menciona el README: `RespuestaTecnica`, `process_text`,
  `ModeloFalsoPrueba`, `LLM_PROVIDER` y `TEMPERATURE`.
- **No se agrega** `.env.example` (hallazgo ⚪ 40 de `INFORME.md`); si el autor quiere, se propone en otra spec.

## Criterios de aceptación

- [x] `README.md` describe el pipeline actual (no la pre-entrega 1) y el flujo `texto → prompt → modelo → RespuestaTecnica`.
- [x] El comando de instalación usa `pip install -r requeriments.txt` (el archivo real) y explica crear y activar el `.env`.
- [x] El README lista las variables del `.env` reales (`LLM_PROVIDER`, `OPENAI_API_KEY`, `OPENAI_MODEL`, `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL`, `TEMPERATURE`) con sus valores por defecto.
- [x] Explica cómo correr `python main.py` y muestra un ejemplo de salida JSON con los 5 campos (`tecnologias`, `nivel_de_criticidad`, `resumen`, `puntos_clave`, `ejemplo_practico`).
- [x] No aparecen `requirements.txt`, `--comparar`, `--temperature` ni menciones a streaming.
- [x] El README explica cómo correr los tests con `python -m pytest -v` y aclara que usan modelos falsos (no gastan tokens).
- [x] La verificación del paso: en una carpeta temporal con una copia de `main.py`, `src/`, `tests/`, `pytest.ini`, `requeriments.txt` y un `.env` de ejemplo con `LLM_PROVIDER="mock"`, los comandos del README (`python main.py` y `python -m pytest -v`) funcionan y muestran el JSON y los 5 tests en verde.
- [x] El README sigue teniendo los **mismos nombres** reales del código y de variables de la tabla de `PLAN.md` / `src/config.py`.
- [x] El README está en español simple, con títulos y bloques de comandos/salida claros (sin jerga innecesaria).
- [x] No se agregaron dependencias, archivos, comandos ni funcionalidades que el código no tenga (solo se documenta lo que existe).

## Commit sugerido

```bash
git add README.md specs/spec-09.md PLAN.md INFORME.md
git commit -m "Preentrega 2 : Versión 1 | Post: README de la pre-entrega 1 con comandos inexistentes | Now: README del pipeline con instalación, .env, JSON de salida y tests (spec-09)"
```

**Descripción:** se reemplazó el README de la pre-entrega 1 por el del pipeline actual: descripción del flujo,
instalación con `requeriments.txt`, variables del `.env` con defaults, ejemplo de salida JSON real y cómo
correr los tests con `python -m pytest -v`.
