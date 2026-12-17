# PLAN · Revisión del pipeline (paso a paso)

> El **plan de revisión** dice **en qué orden** se revisa lo que pide `SPEC.md`.
> Cada paso toca **un archivo o una función** y tiene una **verificación**: no se pasa al siguiente
> hasta que la verificación da bien. Así, si algo falla, sabemos exactamente en qué paso fue.
>
> Cada paso tiene su spec en `specs/spec-NN.md` (hallazgos + mejoras + criterios).
> Se trabaja así: `@spec-hallazgo N` → yo apruebo (`Estado: APROBADO`) → `@spec-aplicar N` → commit → siguiente paso.

## Punto de partida: el código a mano

No se arranca de cero ni se borra nada: se parte de **lo que ya escribí**.
El agente **relee la carpeta** antes de empezar; si algo no coincide con esta tabla, manda el repo.

| Archivo actual | Qué se hace | Por qué |
|---|---|---|
| `src/config.py` | 🔍 Se **revisa** | Que lea el `.env` y que las keys sean `SecretStr` (R3, R8) |
| `src/schemas/models.py` | 🔍 Se **revisa** y ✏️ se completa la validación si falta | Es el corazón de la consigna (R1) |
| `src/prompts/templates.py` | 🔍 Se **revisa** | *system* + *human* con `{texto}` (R2) |
| `src/client/llm.py` | 🔍 Se **revisa** y ✏️ se agrega el modo falso si no está | Permite probar sin gastar tokens (R3) |
| `src/chains/pipeline.py` | 🔍 Se **revisa** y ✏️ se completan reintentos / async / logs | Es donde está casi toda la consigna (R4-R7) |
| `main.py` | 🔍 Se **revisa** | Que se pueda correr y muestre el JSON |
| `requeriments.txt` | ✏️ Se **corrige** (codificación / nombre / librerías faltantes) | Hoy no se puede instalar tal cual (R10) |
| `README.md` | ✏️ Se **completa** | Cómo correrlo + ejemplo de salida (R10) |
| `tests/`, `pytest.ini` | 🆕 **Nuevos** | Los casos de prueba de `SPEC.md` (R5) |
| `.gitignore` | ✏️ Se le agrega `.pytest_cache/` | Para no subir basura |
| `.env`, `.venv/` | 🚫 **No se tocan** | Son míos y son locales |

## Cómo queda la carpeta al final

```
pre-entrega-2/
├── main.py                      🔍 revisado + comentado
├── src/
│   ├── config.py                🔍 revisado
│   ├── schemas/models.py        🔍 revisado (validación completa)
│   ├── prompts/templates.py     🔍 revisado
│   ├── client/llm.py            🔍 revisado (+ modo falso)
│   └── chains/pipeline.py       🔍 revisado (+ reintentos, async, logs)
├── tests/
│   ├── __init__.py              🆕 vacío
│   └── test_pipeline.py         🆕 un test por caso de prueba
├── pytest.ini                   🆕 pythonpath = .
├── requeriments.txt             ✏️ corregido
├── README.md                    ✏️ cómo correrlo + ejemplo JSON
├── INFORME.md                   🆕 los hallazgos de la auditoría
├── specs/                       🆕 spec-01.md … spec-08.md (una por paso)
├── SPEC.md · PLAN.md · AGENTS.md · .opencode/
└── .env · .venv/                🚫 intactos
```

## Nombres que ya existen (NO cambiarlos)

Esta tabla es al revés que en un proyecto nuevo: **no dice qué nombres inventar, sino cuáles respetar**,
porque son los que yo ya usé y los que los tests tienen que buscar.

| Archivo | Nombre actual | Qué es |
|---|---|---|
| `src/config.py` | `Settings` / `settings` | Lee el `.env` (proveedor y keys) |
| `src/schemas/models.py` | `RespuestaTecnica` | El formulario Pydantic |
| `src/prompts/templates.py` | `template` | La plantilla del mensaje |
| `src/client/llm.py` | `obtener_modelo()` | Elige el modelo según `LLM_PROVIDER` |
| `src/chains/pipeline.py` | `crear_cadena_prompt()` | Arma la cadena LCEL |
| `main.py` | `main()` | El ejemplo que se corre |

> Si un nombre hay que cambiarlo sí o sí (porque rompe algo), va **como hallazgo en la spec**,
> con el motivo, y lo apruebo yo. Nunca se renombra de una.

## Qué pide la consigna y dónde se revisa

| La consigna pide | Requisito | Dónde se revisa | Paso |
|---|---|---|---|
| Esquema Pydantic con validación | R1 | `src/schemas/models.py` | 3 |
| Cadena LCEL con `with_structured_output` | R4 | `src/chains/pipeline.py` | 6 |
| Reintentos si falla la validación | R5 | `src/chains/pipeline.py` | 6 |
| Función async con logs de éxito y error | R6, R7 | `src/chains/pipeline.py` | 6 |
| Script de prueba | — | `main.py` | 7 |
| Tests | R5 | `tests/test_pipeline.py` | 8 |
| README con ejemplo de salida JSON | R10 | `README.md` | 9 |

## Pasos

Para cada paso: `@spec-hallazgo N` → aprobar la spec → `@spec-aplicar N` → commit.
El agente marca `[x]` cuando el paso pasó todos sus criterios.

- [ ] **Paso 1 · Auditoría general (sin tocar nada)**
  - Spec: `specs/spec-01.md`
  - Correr `@auditar`: leer todos los archivos y escribir `INFORME.md` con los hallazgos
    clasificados (🔴 Rompe / 🟡 Mejora / 🔵 Comentario / ⚪ Opcional), archivo por archivo.
  - No se modifica ni un archivo de código en este paso.
  - Verificar: `INFORME.md` existe y tiene al menos un hallazgo por archivo de `SPEC.md` §6.

- [ ] **Paso 2 · El entorno y las dependencias (`requeriments.txt`, `.gitignore`)**
  - Spec: `specs/spec-02.md`
  - Corregir `requeriments.txt` (hoy está en una codificación que `pip` no lee) y dejar solo lo que hace falta:
    `langchain-openai`, `langchain-anthropic`, `pydantic-settings`, `python-dotenv`, `pytest`.
  - Agregar `.pytest_cache/` al `.gitignore`.
  - Verificar: `pip install -r requeriments.txt` termina sin error.

- [ ] **Paso 3 · El formulario (`src/schemas/models.py`)**
  - Spec: `specs/spec-03.md`
  - Revisar que cada campo tenga su regla (lista no vacía, criticidad limitada a los valores permitidos,
    resumen con largo mínimo) y que cada uno tenga su comentario.
  - Verificar: `python -c "from src.schemas.models import RespuestaTecnica; RespuestaTecnica(...)"` con un
    valor inválido → `ValidationError`.

- [ ] **Paso 4 · El prompt (`src/prompts/templates.py`)**
  - Spec: `specs/spec-04.md`
  - Revisar que haya mensaje *system* (instrucciones) y *human* con el hueco `{texto}`, y comentarlo.
  - Verificar: `python -c "from src.prompts.templates import template; print(template.invoke({'texto':'Redis no responde'}).to_string())"` → muestra los 2 mensajes.

- [ ] **Paso 5 · El modelo (`src/client/llm.py`, `src/config.py`)**
  - Spec: `specs/spec-05.md`
  - Revisar la elección por `LLM_PROVIDER`, que las keys salgan de `config.py` y que exista un
    **modo falso** (`mock`) para probar sin gastar.
  - Verificar: con `LLM_PROVIDER=mock` en el `.env`, `python -c "from src.client.llm import obtener_modelo; print(obtener_modelo())"` no pide key.

- [ ] **Paso 6 · La cadena, los reintentos y el async (`src/chains/pipeline.py`)**
  - Spec: `specs/spec-06.md`
  - El paso más importante: revisar `prompt | modelo.with_structured_output(...)`, `.with_retry()` hasta 3 intentos,
    la función async que devuelve el análisis o `None`, y los logs de éxito y error.
  - Verificar: `python -c "import asyncio; from src.chains.pipeline import *; ..."` devuelve el esquema y loguea.

- [ ] **Paso 7 · El ejemplo (`main.py`)**
  - Spec: `specs/spec-07.md`
  - Revisar que analice un log de ejemplo e imprima el resultado como JSON legible.
  - Verificar: `python main.py` → muestra el JSON con todos los campos.

- [ ] **Paso 8 · Los tests (`tests/`, `pytest.ini`)**
  - Spec: `specs/spec-08.md`
  - Correr `@testear`: un test por cada caso de prueba de `SPEC.md` §7, con modelos falsos y
    **usando los nombres reales del código**.
  - Verificar: `python -m pytest -v` → todos pasan.

- [ ] **Paso 9 · El README**
  - Spec: `specs/spec-09.md`
  - Completar instalación, cómo correrlo, variables del `.env` y un ejemplo de salida JSON.
  - Verificar: seguir el README en una carpeta nueva y que funcione.

- [ ] **Paso 10 · Cierre: repaso de comentarios**
  - Spec: `specs/spec-10.md`
  - Recorrer todos los archivos tocados y comprobar que leyendo **solo los comentarios** se entiende el flujo.
  - Verificar: tabla final archivo → ¿se entiende solo con comentarios? → ✅ / ❌.
