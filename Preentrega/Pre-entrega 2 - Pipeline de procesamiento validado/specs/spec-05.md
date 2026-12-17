# spec-05 · El modelo (`src/client/llm.py`, `src/config.py`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 5 · **Archivos que toca:** `src/client/llm.py`, `src/config.py` · **Requisitos de SPEC.md:** R3, R8, R9

## Qué hace hoy este código

`src/config.py` define `Settings` (con `pydantic-settings`) y crea `settings` al importar: lee del `.env` el
proveedor (`llm_provider`), las API keys como `SecretStr`, los nombres de modelo y la temperatura.
`src/client/llm.py` tiene `obtener_modelo()`, que devuelve `ChatOpenAI` o `ChatAnthropic` según
`LLM_PROVIDER` y valida que esté la key antes de crear el cliente.

## Comprobación hecha (no supuesta)

```
environment LLM_PROVIDER=mock
  -> Settings() da ValidationError: llm_provider debe ser 'openai' o 'anthropic'
  -> obtener_modelo() no tiene rama mock
FakeListChatModel(...).with_structured_output(RespuestaTecnica)
  -> NotImplementedError: with_structured_output is not implemented for this model
(probado) una subclase de FakeListChatModel que devuelve RunnableLambda(lambda: schema(**ejemplo))
  -> funciona con `template | modelo` en sync y en async
```

> Ojo para el paso 6: el modelo falso **tiene que implementar `with_structured_output`**, porque la cadena
> llama a `modelo.with_structured_output(RespuestaTecnica)`. Un `FakeListChatModel` pelado no sirve.

## Hallazgos

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🔴 Rompe | `src/config.py:9` | `llm_provider: Literal["openai", "anthropic"]` **no acepta `mock`** | Sin modo falso no se puede probar ni testear sin gastar tokens; la verificación del paso 5 falla con `ValidationError` (R3) |
| 2 | 🔴 Rompe | `src/client/llm.py:6-25` | `obtener_modelo()` no tiene rama para `mock` | Aunque config lo acepte, hoy caería en el `raise` final ("Proveedor de LLM desconocido") |
| 3 | 🟡 Mejora | `src/config.py:15` | `temperature: float = 1` | Para extraer datos estructurados conviene `0`: menos invención, menos reintentos (INFORME 7) |
| 4 | 🟡 Mejora | `src/config.py:20` | `settings = Settings()` suelto al importar | Si el `.env` tiene un valor inválido (ej. `LLM_PROVIDER=foo`), salta un stacktrace de pydantic en vez de un mensaje claro (`SPEC.md` §5: "mensaje claro al arrancar, no un stacktrace") |
| 5 | 🟡 Mejora | `src/client/llm.py:14,23,25` | `max_retries=3` es el reintento **de red** del cliente y el `raise` final es inalcanzable | Conviene aclarar en comentarios que no es el `.with_retry()` de la cadena (R5, paso 6) y que el último `raise` es red de seguridad (INFORME 16, 17) |
| 6 | 🔵 Comentario | `src/config.py:1-20`, `src/client/llm.py:1-25` | Sin docstring de archivo ni comentarios; `model_name` no tiene docstring | R9: explicar qué lee cada archivo del `.env`, dónde está en el flujo y qué es `SecretStr` |
| 7 | ⚪ Opcional | `src/config.py:11,13` | Nombres de modelo por defecto hardcodeados (`gpt-6-luna`, `claude-haiku-5-5`) | Se dejan como están (INFORME 10); solo verificar que existan antes de entregar |

## Cambios propuestos

### 1 · Aceptar `mock` en config (obligatorio)

```diff
-    llm_provider: Literal["openai", "anthropic"] = "anthropic"
+    llm_provider: Literal["openai", "anthropic", "mock"] = "anthropic"
```

**Por qué:** `mock` es el modo falso que pide R3.
**Para qué:** poder elegir el modelo falso desde el `.env` sin tocar código.

### 2 · Modo falso en `llm.py` (obligatorio)

Se agrega una clase chica `ModeloFalso` (subclase de `FakeListChatModel`) que devuelve un `RunnableLambda`
con un análisis de ejemplo, y su rama en `obtener_modelo()`:

```diff
 from langchain_core.language_models.chat_models import BaseChatModel
+from langchain_core.language_models.fake_chat_models import FakeListChatModel
+from langchain_core.runnables import RunnableLambda
 from langchain_openai import ChatOpenAI
 from langchain_anthropic import ChatAnthropic
 from src.config import settings

+class ModeloFalso(FakeListChatModel):
+    """Modelo de mentira para LLM_PROVIDER=mock: se comporta como un mock en Jest."""
+
+    def with_structured_output(self, schema, **kwargs):
+        """Devuelve un runnable que entrega siempre un análisis de ejemplo con la forma del schema."""
+        ejemplo = {
+            "tecnologias": ["Redis"],
+            "nivel_de_criticidad": "alto",
+            "resumen": "Redis no responde porque se llenó la memoria del servidor.",
+            "puntos_clave": ["La memoria está llena", "El servicio quedó caído"],
+            "ejemplo_practico": "Revisar maxmemory en redis.conf y borrar claves viejas.",
+        }
+        return RunnableLambda(lambda _entrada: schema(**ejemplo))
+
 def obtener_modelo() -> BaseChatModel:
+    if settings.llm_provider == "mock":
+        return ModeloFalso(responses=["mock"])
+
     if settings.llm_provider == "openai":
```

**Por qué:** el modelo falso tiene que responder a `.with_structured_output(RespuestaTecnica)` como lo haría uno real.
**Para qué:** que `template | modelo` funcione de punta a punta en `mock` sin internet ni API key (sirve para `main.py` y los tests del paso 8).

### 3 y 4 · Temperatura y error claro del `.env` (mejoras)

```diff
-    temperature: float = 1
+    temperature: float = 0
...
-settings = Settings()
+try:
+    settings = Settings()
+except Exception as error:
+    raise SystemExit(f"Error en el .env: {error}")
```

**Por qué:** `0` reduce invenciones; `SystemExit("mensaje")` imprime el mensaje y corta sin traceback.
**Para qué:** menos reintentos y que un `.env` mal escrito avise claro al arrancar (`SPEC.md` §5).

### 5 y 6 · Comentarios (R9 / INFORME 16, 17, 18)

```diff
+"""Lee el .env y expone `settings`: proveedor (openai, anthropic o mock), keys y modelos.
+
+Está al principio del flujo: texto → prompt → modelo → RespuestaTecnica.
+Las keys se leen como SecretStr: se usan, pero no se muestran en logs ni prints (como un password en TS).
+"""
+
+# Literal: el campo solo acepta uno de los textos permitidos (como z.enum en Zod).
 from typing import Literal
 from pydantic import SecretStr
+# BaseSettings: lee las variables del .env y las valida como campos de esta clase.
 from pydantic_settings import BaseSettings, SettingsConfigDict
```
- en `config.py`: comentario arriba de `Settings`, de cada bloque de campos, de la `property model_name` (con su docstring de una línea) y del `try/except`.
- en `llm.py`: docstring de archivo (qué elige y dónde está en el flujo), docstring de una línea en `obtener_modelo()` y en `with_structured_output()`, comentarios arriba de cada `if`, y al lado de cada `max_retries=3`:

```diff
-            max_retries=3,
+            max_retries=3,  # reintentos de red del cliente (no es el .with_retry() de la cadena)
```
```diff
+    # Red de seguridad: config.py ya limita el proveedor con Literal, así que esto no debería pasar.
     raise ValueError(f"Proveedor de LLM desconocido: {settings.llm_provider}")
```

**Por qué:** R9 pide poder entender cada archivo solo con sus comentarios.
**Para qué:** que quede claro qué es `SecretStr`, qué es el modo `mock` y que `max_retries` no es el reintento de validación.

## Lo que NO se toca en este paso

- **No se toca `.env`**: `LLM_PROVIDER` lo agrega/edita el autor en su copia local (INFORME 38); la verificación se hace con la variable de entorno `LLM_PROVIDER=mock` (pisa el `.env`).
- **No se toca `.venv/`** ni se instalan paquetes (`FakeListChatModel` y `RunnableLambda` ya vienen con `langchain-core`).
- **No se cambia** `src/chains/pipeline.py` (`.with_retry()`, función async y logs son el paso 6), ni `main.py` (paso 7), ni `src/prompts/`, ni `src/schemas/`.
- **No se renombran** `Settings`, `settings`, `obtener_modelo` ni los campos de `Settings`; **no se cambia** el valor de `max_retries=3` ni los nombres de modelo por defecto.
- **No se agregan** otras variables al `.env`/`Settings` ni dependencias nuevas (solo `langchain_core`, que ya está).

## Criterios de aceptación

- [x] `Settings(llm_provider="mock")` es válido, y `LLM_PROVIDER=foo` corta con un mensaje que empieza con `Error en el .env:` sin stacktrace.
- [x] Con `LLM_PROVIDER=mock`, `obtener_modelo()` devuelve un `ModeloFalso` (subclase de `BaseChatModel`) **sin pedir ninguna key**.
- [x] `obtener_modelo().with_structured_output(RespuestaTecnica)` en modo `mock` devuelve una `RespuestaTecnica` válida con al menos una tecnología.
- [x] Con `LLM_PROVIDER=openai` sin `OPENAI_API_KEY` sigue dando `ValueError("Falta configurar OPENAI_API_KEY en el .env")` (comportamiento actual, no se rompe).
- [x] Las keys siguen como `SecretStr` en `settings` y en el código no hay ninguna key escrita a mano (`grep "sk-"` en `src/` y `main.py` no encuentra nada).
- [x] `temperature` por defecto es `0`.
- [x] La verificación del paso: con `LLM_PROVIDER=mock` en el entorno (`$env:LLM_PROVIDER="mock"`), `python -c "from src.client.llm import obtener_modelo; print(obtener_modelo())"` → muestra el modelo falso (`responses=['mock']`) y no pide key.
- [x] El código sigue teniendo los **mismos nombres** de la tabla de `PLAN.md` (`Settings`, `settings`, `obtener_modelo`, etc.). El único nombre nuevo es `ModeloFalso`, pedido por esta spec.
- [x] Cada bloque tocado tiene su comentario en español simple (`AGENTS.md`): docstrings de archivo y de funciones, comentarios de bloques numerados y explicación de `SecretStr` y del modo `mock`.
- [x] No se agregaron dependencias ni archivos que la spec no pida; no se agregaron clases salvo `ModeloFalso`.

## Commit sugerido

```bash
git add src/config.py src/client/llm.py specs/spec-05.md PLAN.md INFORME.md
git commit -m "Preentrega 2 : Versión 1 | Post: sin modo mock, temperature=1 y settings sin aviso claro | Now: LLM_PROVIDER=mock con ModeloFalso, temperature=0, error claro del .env y comentarios (spec-05)"
```

**Descripción:** se agregó `mock` a `llm_provider` y la clase `ModeloFalso` (subclase de `FakeListChatModel`
que implementa `with_structured_output`) para probar de punta a punta sin API key ni tokens. Además
`temperature` pasa a `0`, un `.env` inválido corta con `Error en el .env:` sin stacktrace y se agregaron
docstrings y comentarios en `config.py` y `llm.py`.
