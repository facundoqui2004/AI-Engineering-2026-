# spec-12 · Estructura del entregable igual al árbol de `PLAN.md`

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** cierre (después de spec-11) · **Archivos que toca:** `models.py`, `templates.py`, `llm.py`, `pipeline.py`, `config.py`, `main.py`, `tests/test_pipeline.py`, `pytest.ini`, `requeriments.txt`, `.env.example` (nuevo), `PLAN.md`, `SPEC.md`, `README.md`, `AGENTS.md` · **Requisitos de SPEC.md:** R1-R10 (no cambia la lógica, solo dónde está y cómo se llama)

> Esta spec reemplaza la versión anterior de la spec-12 (borrar los `__init__.py` de `src/`), que quedó vieja
> porque `src/` ya no existe y el árbol de `PLAN.md` cambió.

## Qué hace hoy este código

El autor movió los 5 archivos de `src/` a la raíz y borró `src/`. Hoy hay en la raíz `config.py`, `models.py`,
`templates.py`, `llm.py` y `pipeline.py` (idénticos a los de antes), pero **el proyecto no corre**: todos los
imports siguen diciendo `from src....`.

```
python main.py      -> ModuleNotFoundError: No module named 'src'
python -m pytest    -> ERROR tests/test_pipeline.py (no llega a correr ningún test)
```

El árbol de "Cómo queda la carpeta al final" de `PLAN.md` (el que se evalúa) pide otra cosa:

```
config.py · schemas.py (AnalisisTecnico) · chain.py (prompt | modelo + reintentos + process_text())
main.py · tests/__init__.py · tests/test_chain.py · pytest.ini · requirements.txt · .env.example · .env
```

Además, `PLAN.md` se contradice: el árbol es el nuevo, pero las tablas y los pasos siguen nombrando
`src/...`, `RespuestaTecnica`, `test_pipeline.py` y `requeriments.txt`. `SPEC.md` también nombra `src/...`.

## Decisiones del autor (respondidas antes de escribir esta spec)

1. `template` (prompt) y `obtener_modelo()` (con `ModeloFalso`) van **dentro de `chain.py`**.
2. La clase se **renombra** `RespuestaTecnica` → `AnalisisTecnico`.
3. `requeriments.txt` se **renombra** a `requirements.txt` y se **crea** `.env.example`.

## Comprobación hecha (no supuesta)

Se armó la estructura nueva completa en una carpeta temporal (el repo no se tocó) y se corrió todo:

```
python main.py (LLM_PROVIDER=mock)  -> INFO: Análisis completado con éxito ... + JSON con los 5 campos
python -m pytest -v                 -> tests/test_chain.py: 5 passed
template.invoke({'texto': 'Redis no responde'})        -> System: ... / Human: Analizá este texto técnico: Redis no responde
AnalisisTecnico(tecnologias=[], ...)                    -> ValidationError
grep "src\|RespuestaTecnica\|llm.py\|requeriments" *.py tests/*.py pytest.ini   -> sin resultados
```

## Hallazgos

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🔴 Rompe | `main.py:10`, `pipeline.py:14-16`, `llm.py:15`, `tests/test_pipeline.py:16-18` | 8 imports `from src....` apuntan a una carpeta que no existe | No corre ni el ejemplo ni los tests |
| 2 | 🔴 Rompe | raíz | Los archivos no coinciden con el árbol de `PLAN.md`: hay `models.py`, `templates.py`, `llm.py`, `pipeline.py` donde se piden `schemas.py` y `chain.py` | La estructura del entregable se evalúa |
| 3 | 🔴 Rompe | `models.py:14` | La clase se llama `RespuestaTecnica`; el árbol pide `AnalisisTecnico` | Mismo motivo; decisión 2 del autor |
| 4 | 🔴 Rompe | `tests/test_pipeline.py:83` | El test de logs escucha el logger `"src.chains.pipeline"`; en `chain.py` el logger se llama `"chain"` | Si no se cambia, el test 3 (`test_siempre_mal_devuelve_none`) no ve el log de error y falla |
| 5 | 🔴 Rompe | `tests/test_pipeline.py`, `requeriments.txt` | El árbol pide `tests/test_chain.py` y `requirements.txt` | Estructura evaluada; decisión 3 del autor |
| 6 | 🟡 Mejora | raíz | No existe `.env.example` (ya anotado en `INFORME.md`, hallazgo 40) y el árbol lo pide | El que clona el repo no sabe qué variables van en el `.env` |
| 7 | 🟡 Mejora | `PLAN.md:14-24, 55-77, 92-139`, `SPEC.md:23-28, 48, 71-75, 90`, `README.md:9, 12, 35`, `AGENTS.md:82` | Siguen nombrando las rutas y nombres viejos | Los documentos del contrato tienen que coincidir con el código; si no, el próximo `@auditar` encuentra contradicciones |
| 8 | 🔵 Comentario | `config.py:3, 31`, `pytest.ini:2` | Los comentarios nombran `RespuestaTecnica`, `llm.py` y "importar `src`" | Comentarios que mienten confunden más que no tenerlos |

## Cambios propuestos

Todos son **obligatorios** (la estructura se evalúa), salvo el 6, que es una mejora que pide el árbol.
Los archivos se mueven con `git mv` cuando están en git, así queda el historial y se puede volver atrás.
**No cambia ninguna línea de lógica**: solo nombres, imports y comentarios.

### 1) `models.py` → `schemas.py` y la clase pasa a `AnalisisTecnico`

```diff
- models.py
+ schemas.py
...
- class RespuestaTecnica(BaseModel):
+ class AnalisisTecnico(BaseModel):
```

(y `RespuestaTecnica` → `AnalisisTecnico` en el docstring del archivo, líneas 1 y 3).

### 2) `templates.py` + `llm.py` + `pipeline.py` → `chain.py` (se borran los tres)

El contenido se copia **tal cual**, en este orden y con bloques numerados (el orden en que se usa en el flujo):

```
"""Docstring: centro del flujo texto → prompt → modelo → AnalisisTecnico; qué tiene y en qué orden."""
imports (los de los tres archivos, sin repetir) + from config import settings + from schemas import AnalisisTecnico
logger = logging.getLogger(__name__)
# 1) PROMPT              -> template              (de templates.py, sin cambios)
# 2) MODO FALSO          -> class ModeloFalso     (de llm.py, sin cambios)
# 3) MODELO              -> obtener_modelo()      (de llm.py, sin cambios)
# 4) CADENA              -> crear_cadena_prompt() (de pipeline.py, RespuestaTecnica → AnalisisTecnico)
# 5) FUNCIÓN PRINCIPAL   -> process_text()        (de pipeline.py, RespuestaTecnica → AnalisisTecnico)
```

Imports que cambian:

```diff
- from src.config import settings
- from src.prompts.templates import template
- from src.client.llm import obtener_modelo
- from src.schemas.models import RespuestaTecnica
+ from config import settings
+ from schemas import AnalisisTecnico
```

(`template` y `obtener_modelo` ya no se importan: están en el mismo archivo.) Queda en unas 125 líneas,
con todas las funciones por debajo de 30 líneas.

### 3) `main.py`

```diff
- Es la punta del flujo: texto → prompt → modelo → RespuestaTecnica.
+ Es la punta del flujo: texto → prompt → modelo → AnalisisTecnico.
...
- from src.chains.pipeline import process_text
+ from chain import process_text
```

### 4) `tests/test_pipeline.py` → `tests/test_chain.py`

```diff
- from src.chains.pipeline import crear_cadena_prompt, process_text
- from src.config import settings
- from src.schemas.models import RespuestaTecnica
+ from chain import crear_cadena_prompt, process_text
+ from config import settings
+ from schemas import AnalisisTecnico
...
-     with caplog.at_level(logging.ERROR, logger="src.chains.pipeline"):
+     with caplog.at_level(logging.ERROR, logger="chain"):
```

(y `RespuestaTecnica` → `AnalisisTecnico` en las líneas 62, 73, 96 y 104 y en los docstrings).

### 5) `config.py`, `pytest.ini`, `requeriments.txt` → `requirements.txt` (solo comentarios)

```diff
  config.py
- Está al principio del flujo: texto → prompt → modelo → RespuestaTecnica.
+ Está al principio del flujo: texto → prompt → modelo → AnalisisTecnico.
-     # Nombre del modelo del proveedor activo (evita repetir el if en llm.py).
+     # Nombre del modelo del proveedor activo (evita repetir el if en chain.py).

  pytest.ini
- # Agrega la raíz del proyecto al path para importar `src` (como NODE_PATH en JS).
+ # Agrega la raíz del proyecto al path para importar config, schemas y chain (como NODE_PATH en JS).

  requirements.txt (renombrado)
- # Dependencias directas del proyecto. Se instalan con: pip install -r requeriments.txt
+ # Dependencias directas del proyecto. Se instalan con: pip install -r requirements.txt
```

> `PLAN.md` dice "config.py ♻️ sin cambios": la lógica no se toca, solo esas 2 líneas de comentario.

### 6) `.env.example` (nuevo)

Solo los **nombres** de las variables, sin ninguna key. El `.env` no se toca.

```
# Copiá este archivo como .env y completá tus valores. El .env nunca se sube.
# Proveedor: openai, anthropic o mock (mock = modo falso, no pide key).
LLM_PROVIDER=mock
OPENAI_API_KEY=
OPENAI_MODEL=gpt-6-luna
ANTHROPIC_API_KEY=
ANTHROPIC_MODEL=claude-haiku-5-5
```

### 7) Documentos: `PLAN.md`, `SPEC.md`, `README.md`, `AGENTS.md`

Reemplazar en cada uno las rutas y nombres viejos por los nuevos, sin cambiar nada más:

| Antes | Después |
|---|---|
| `src/config.py` | `config.py` |
| `src/schemas/models.py` | `schemas.py` |
| `src/prompts/templates.py`, `src/client/llm.py`, `src/chains/pipeline.py` | `chain.py` |
| `RespuestaTecnica` | `AnalisisTecnico` |
| `tests/test_pipeline.py` | `tests/test_chain.py` |
| `requeriments.txt` | `requirements.txt` |
| `from src.X.Y import` (en las verificaciones de los pasos) | `from config/schemas/chain import` |

Y en `SPEC.md:90` ("No se rediseña la arquitectura de carpetas (`src/...` se respeta tal como está)") pasa a
decir que la estructura es la del árbol de `PLAN.md`. En la tabla "Nombres que ya existen" de `PLAN.md`,
`template` y `obtener_modelo()` quedan en `chain.py` y la clase pasa a `AnalisisTecnico`.

## Lo que NO se toca en este paso

- **Ninguna línea de lógica**: validaciones, prompt, modelos, reintentos, logs y tests hacen exactamente lo mismo.
- **No se renombran** funciones ni variables: `settings`, `Settings`, `template`, `ModeloFalso`, `obtener_modelo()`,
  `crear_cadena_prompt()`, `process_text()` y `main()` quedan iguales. Solo cambia la clase (decisión 2).
- **No se tocan** `.env`, `.venv/`, `tests/__init__.py`, `.gitignore` (ya tiene `.pytest_cache/`) ni `.opencode/`.
- **No se reescriben** `INFORME.md` ni `specs/spec-01.md` … `spec-11.md`: son el historial de lo que se hizo,
  con los nombres de ese momento.

## Criterios de aceptación

- [x] La raíz tiene `config.py`, `schemas.py`, `chain.py`, `main.py`, `tests/__init__.py`, `tests/test_chain.py`,
      `pytest.ini`, `requirements.txt`, `.env.example` y **no** tiene `models.py`, `templates.py`, `llm.py`,
      `pipeline.py`, `requeriments.txt`, `tests/test_pipeline.py` ni `src/`.
- [x] `grep -rn "src\.\|RespuestaTecnica\|requeriments" *.py tests/ pytest.ini requirements.txt` → sin resultados.
- [x] `python main.py` (con `LLM_PROVIDER=mock`) muestra el JSON con los 5 campos.
- [x] `python -m pytest -v` → 5 tests `PASSED` (antes: `pip install -r requirements.txt`, porque hoy `pytest` no está en `.venv`).
- [x] `python -c "from chain import template; print(template.invoke({'texto':'Redis no responde'}).to_string())"` → 2 mensajes.
- [x] `python -c "from schemas import AnalisisTecnico; AnalisisTecnico(tecnologias=[], ...)"` → `ValidationError`.
- [x] `.env.example` no tiene ningún valor de key y el `.env` no cambió.
- [x] `PLAN.md`, `SPEC.md`, `README.md` y `AGENTS.md` ya no nombran `src/`, `RespuestaTecnica`, `test_pipeline.py` ni `requeriments.txt`.
- [x] `chain.py` tiene docstring de archivo, bloques numerados y docstring en cada función (`AGENTS.md`, "Cómo comentar").

## Commit sugerido

```bash
git add -A .
git commit -m "Preentrega 2 : Versión 1 | [Post: código en src/ con 5 archivos y RespuestaTecnica | Now: estructura del árbol de PLAN.md (config, schemas, chain, test_chain, requirements, .env.example)] (spec-12)"
```

**Descripción:** se pasó a la estructura que se evalúa: `models.py` → `schemas.py` (clase `AnalisisTecnico`),
`templates.py` + `llm.py` + `pipeline.py` → `chain.py`, `test_pipeline.py` → `test_chain.py`,
`requeriments.txt` → `requirements.txt`, y se creó `.env.example`. Se actualizaron los imports y los documentos.
No cambió ninguna lógica.
