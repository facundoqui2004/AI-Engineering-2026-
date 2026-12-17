# spec-06 · La cadena, los reintentos y el async (`src/chains/pipeline.py`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 6 · **Archivos que toca:** `src/chains/pipeline.py` · **Requisitos de SPEC.md:** R4, R5, R6, R7, R9

## Qué hace hoy este código

`src/chains/pipeline.py` define `crear_cadena_prompt()`, que pide el modelo con `obtener_modelo()`, le aplica
`with_structured_output(RespuestaTecnica)` y devuelve la cadena LCEL `template | modelo_estructurado`. El archivo
tiene 9 líneas: no tiene reintentos, ni función async principal, ni logs, ni comentarios.

## Comprobación hecha (no supuesta)

Con un modelo falso que lanza `ValidationError` la 1ª vez y devuelve un resultado válido la 2ª:

```
sin .with_retry(): el error sale en la 1ª llamada, no reintenta.
modelo_estructurado.with_retry(stop_after_attempt=3) + await cadena.ainvoke(...):
  mal, bien    -> RespuestaTecnica | llamadas: 2
  siempre mal  -> ValidationError | llamadas: 3
  bien         -> RespuestaTecnica | llamadas: 1
  (probado en sync y en async; el caso "siempre mal" tarda ~3 s por la espera del retry)
```

`logger.info` y `logger.error` se ven en consola cuando se activa `logging.basicConfig(level=logging.INFO)`.
Sin configurar logging, el log de error igual sale por stderr, pero el de éxito no se muestra.

## Hallazgos

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🔴 Rompe | `src/chains/pipeline.py:7-9` | La cadena no tiene `.with_retry(stop_after_attempt=3)` | Si el modelo completa mal el formulario, el error sale en el 1er intento y no reintenta. R5 pide reintentar hasta 3 veces |
| 2 | 🔴 Rompe | `src/chains/pipeline.py:1-9` | No existe la función async principal que reciba un texto y devuelva `RespuestaTecnica` o `None`; tampoco hay `try/except` ni logs de éxito y error | R6 y R7: con una key inválida o sin internet, hoy la excepción se propaga y el programa se cae. Hace falta una función `async` que atrape el error, loguee y devuelva `None` |
| 3 | 🟡 Mejora | `src/chains/pipeline.py:5` | `crear_cadena_prompt()` no acepta un modelo opcional para inyectar | Los tests del paso 8 necesitan un modelo falso que falle la 1ª vez y acierte la 2ª para probar el retry sin gastar tokens |
| 4 | 🟡 Mejora | `src/chains/pipeline.py:5` | `crear_cadena_prompt()` no declara qué devuelve | Las demás funciones del proyecto tienen tipo de retorno; va `-> Runnable` |
| 5 | 🔵 Comentario | `src/chains/pipeline.py:1-9` | Sin docstring de archivo ni de funciones, sin comentarios de bloques ni paralelo con JavaScript | R9/`AGENTS.md`: es el archivo que explica el flujo entero y tiene que entenderse leyendo solo los comentarios |

## Cambios propuestos

> **Nombre nuevo:** se propone `process_text` (el mismo que ya figura en `INFORME.md`, hallazgo 20) y el
> parámetro opcional `modelo=None` en `crear_cadena_prompt`. No se renombra nada existente. Si preferís que la
> función se llame distinto (por ejemplo `procesar_texto`), decime antes de aprobar y actualizo la spec y la
> verificación.

### 1 · Reintentos con `.with_retry()` (obligatorio)

```diff
+from langchain_core.runnables import Runnable
 from src.prompts.templates import template
 from src.client.llm import obtener_modelo
 from src.schemas.models import RespuestaTecnica

 def crear_cadena_prompt():
     modelo = obtener_modelo()
     modelo_estructurado = modelo.with_structured_output(RespuestaTecnica)
+    modelo_con_reintentos = modelo_estructurado.with_retry(stop_after_attempt=3)

-    return template | modelo_estructurado
+    return template | modelo_con_reintentos
```

**Por qué:** hoy el error del formulario no se reintenta y R5 pide hasta 3 intentos.
**Para qué:** si el modelo completa mal el formulario, LangChain reintenta solo; al 3er fallo recién lanza la excepción.

### 2 · Función async con logs y `None` al fallar (obligatorio)

Se agrega `import logging`, un `logger`, y la función `process_text`:

```diff
+import logging
...
+from langchain_core.runnables import Runnable
...
+logger = logging.getLogger(__name__)
...
+async def process_text(texto: str, cadena: Runnable | None = None) -> RespuestaTecnica | None:
+    """Analiza un texto con la cadena y devuelve RespuestaTecnica o None si falla."""
+    try:
+        if cadena is None:
+            cadena = crear_cadena_prompt()
+
+        resultado = await cadena.ainvoke({"texto": texto})
+        logger.info("Análisis completado con éxito: %s", resultado.resumen)
+        return resultado
+    except Exception as error:
+        logger.error("Error al analizar el texto: %s", error)
+        return None
```

**Por qué:** R6 pide una función async principal y R7 pide log de éxito, log de error y devolver `None` sin caerse.
**Para qué:** cualquier falla (validación, key inválida, sin internet) queda en el log y devuelve `None` en vez de un traceback; `await` funciona igual que en JavaScript.

> La llamada a `crear_cadena_prompt()` va **dentro** del `try` para que también atrape el `ValueError` de una
> API key faltante y devuelva `None`. El parámetro `cadena=None` permite pasarle una cadena falsa desde los tests.

### 3, 4 y 5 · Modelo inyectable, tipo de retorno y comentarios (mejoras)

```diff
+from langchain_core.language_models.chat_models import BaseChatModel
...
-def crear_cadena_prompt():
+def crear_cadena_prompt(modelo: BaseChatModel | None = None) -> Runnable:
+    """Arma la cadena LCEL; si no recibe un modelo, usa el de config.py."""
+    # Si no inyectan un modelo (por ejemplo un falso en los tests), se elige según LLM_PROVIDER.
+    if modelo is None:
+        modelo = obtener_modelo()
-    modelo = obtener_modelo()
     modelo_estructurado = modelo.with_structured_output(RespuestaTecnica)
     modelo_con_reintentos = modelo_estructurado.with_retry(stop_after_attempt=3)
     return template | modelo_con_reintentos
```

El archivo queda con:

- Docstring de archivo (qué hace y dónde está en el flujo `texto → prompt → modelo → RespuestaTecnica`).
- Comentarios numerados `# 1) CADENA` y `# 2) FUNCIÓN PRINCIPAL`.
- Docstring de una línea en `crear_cadena_prompt()` y en `process_text()`.
- Comentarios cortos en el `if`, en `.with_structured_output(...)`, en `.with_retry(...)`, en el `try/except`
  y en el `await`, con los paralelos de JavaScript (`async`/`await` y `retry`).
- Comentario en el `logger` explicando que guarda el registro de éxito y error.

**Por qué:** sin modelo opcional los tests no pueden inyectar un falso; sin anotación no queda claro qué devuelve;
sin comentarios no se cumple R9.
**Para qué:** poder testear el retry con un modelo falso, que el tipo de retorno sea explícito y que el archivo
se entienda leyendo solo los comentarios.

## Lo que NO se toca en este paso

- **No se toca `main.py`**: ahí se sigue llamando a `crear_cadena_prompt()` directo. Pasarlo a `process_text`,
  agregar `try/except`, `logging.basicConfig(level=logging.INFO)` para ver el log de éxito en consola e imprimir
  el JSON es el **paso 7**.
- **No se toca** `src/config.py`, `src/schemas/models.py`, `src/prompts/templates.py`, `src/client/llm.py`,
  `README.md`, `.env` ni `.venv/`.
- **No se cambia** el nombre `crear_cadena_prompt` ni la cadena `template | ...` ni
  `with_structured_output(RespuestaTecnica)` (R4 se mantiene).
- **No se agregan** loops de reintento propios, `tenacity`, clases, archivos ni dependencias: se usa el
  `.with_retry()` de LangChain y el `logging` de la biblioteca estándar.
- **No se cambia** `max_retries=3` de `src/client/llm.py`: ese es el reintento de red del cliente, no el de
  validación de la cadena.

## Criterios de aceptación

- [x] `crear_cadena_prompt()` sigue armando la cadena LCEL y con `LLM_PROVIDER=mock` devuelve una `RespuestaTecnica` (no un texto).
- [x] `crear_cadena_prompt` acepta un `modelo` opcional: sin argumento usa `obtener_modelo()`, y con un modelo falso lo usa a él.
- [x] La cadena tiene `.with_retry(stop_after_attempt=3)`.
- [x] Con un modelo falso que falla la validación la 1ª vez y acierta la 2ª, `process_text` devuelve una `RespuestaTecnica` y el modelo se llamó 2 veces (R5).
- [x] Con un modelo falso que falla siempre, `process_text` devuelve `None`, el modelo se llamó 3 veces y se emitió un log de error (R5, R6, R7).
- [x] Con una cadena que lanza una excepción (simulando key inválida o sin internet), `process_text` devuelve `None` y emite un log de error, sin propagar la excepción (R7).
- [x] En el caso exitoso se emite un log de éxito a nivel INFO (R7).
- [x] La verificación del paso: `$env:LLM_PROVIDER="mock"` y `python -c "import asyncio, logging; logging.basicConfig(level=logging.INFO); from src.chains.pipeline import process_text; r = asyncio.run(process_text('Redis no responde')); print(type(r).__name__, r.tecnologias if r else None)"` → muestra un log INFO de éxito y `RespuestaTecnica` con al menos una tecnología.
- [x] El código sigue teniendo los **nombres** de la tabla de `PLAN.md`: `crear_cadena_prompt` (sin renombrar); el único nombre nuevo es `process_text`, y los parámetros nuevos son `modelo` y `cadena`.
- [x] Cada bloque tocado tiene su comentario en español simple (`AGENTS.md`): docstring de archivo y de funciones, bloques numerados, comentarios del `if`, `try/except`, `.with_retry()` y `await`, con paralelos de JavaScript.
- [x] No se agregaron dependencias, clases ni archivos que la spec no pida (solo `logging` de la stdlib y `Runnable`/`BaseChatModel` de `langchain_core`).

## Commit sugerido

```bash
git add src/chains/pipeline.py specs/spec-06.md PLAN.md INFORME.md
git commit -m "Preentrega 2 : Versión 1 | Post: cadena sin reintentos ni función async | Now: with_retry de 3 intentos, process_text async con logs y None, modelo inyectable y comentarios (spec-06)"
```

**Descripción:** se agregó `.with_retry(stop_after_attempt=3)` a la cadena y se creó la función async
`process_text` con `try/except`, log de éxito (INFO), log de error (ERROR) y `None` si falla. Además
`crear_cadena_prompt` acepta un `modelo` opcional, declara `-> Runnable` y el archivo quedó comentado y
con docstrings.
