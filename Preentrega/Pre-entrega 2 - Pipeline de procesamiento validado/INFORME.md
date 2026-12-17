# INFORME de revisión · 2026-12-17

## Resumen en 5 líneas

El esqueleto está bien pensado y la separación en `src/` (config, schemas, prompts, client, chains) es clara y
correcta. Lo que falta es casi todo lo que la consigna pide **alrededor** de la cadena: no hay reintentos
(`.with_retry()`), no hay una función async con manejo de errores y logs, y no hay tests. Además hay una
validación de Pydantic que valida **de más** (`puntos_clave` exige 10 puntos) y otra con el nombre viejo (`min_items`, que sigue andando pero está deprecado).
El `requeriments.txt` no se puede instalar (está guardado en UTF-16 y tiene paquetes que no existen) y el
`README.md` todavía describe la pre-entrega 1. Es medio día de trabajo, nada de rehacer.

## Semáforo por requisito

| Requisito de SPEC.md | Estado | Dónde |
|---|---|---|
| R1 Esquema Pydantic con validación real | ✅ | `src/schemas/models.py:17-41` (resuelto en spec-03) |
| R2 Prompt con *system* + *human* y hueco | ✅ | `src/prompts/templates.py:3-15` (hueco `{texto}`, resuelto en spec-04) |
| R3 Modelo según `LLM_PROVIDER` (+ modo falso) | ✅ | `src/config.py:19`, `src/client/llm.py:19-64` (resuelto en spec-05) |
| R4 Cadena LCEL con `with_structured_output` | ✅ | `src/chains/pipeline.py:23-35` (resuelto en spec-06) |
| R5 Reintentos hasta 3 veces por validación | ✅ | `src/chains/pipeline.py:33` (resuelto en spec-06) |
| R6 Función async que devuelve el análisis o `None` | ✅ | `src/chains/pipeline.py:39-54` (resuelto en spec-06) |
| R7 Logs de éxito y error, no se cae | ✅ | `src/chains/pipeline.py:41-54` (resuelto en spec-06) |
| R8 Keys desde el `.env` vía `config.py` | ✅ | `src/config.py:10,12`, `src/client/llm.py:13,22` |
| R9 Comentarios según `AGENTS.md` | ✅ | todos los archivos de código comentados (config, models, templates, llm, pipeline, main y tests; repaso final en spec-10) |
| R10 Instala y se puede seguir el README | ✅ | `requeriments.txt` (spec-02) y `README.md` (spec-09); verificado en carpeta temporal con `mock` |

## Hallazgos por archivo

### `src/schemas/models.py`
**Qué hace:** define `RespuestaTecnica`, el formulario Pydantic con 5 campos que el modelo tiene que completar.

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🟡 Mejora | 8 y 22 | `min_items = 1` es el nombre viejo de Pydantic v1. En 2.14 **todavía valida**, pero avisa (`PydanticDeprecatedSince20`) y se saca en v3 | La lista vacía **sí** da `ValidationError` (probado). Lo que molesta es el aviso y la bomba a futuro. Va `min_length=1` → ✅ resuelto en spec-03 |
| 2 | 🔴 Rompe | 20 | `Annotated[list[str], StringConstraints(min_length=10)]` en 2.14 se aplica a la **lista**: exige **10 puntos como mínimo** (probado: 3 puntos → `ValidationError`) | Valida **de más**: una respuesta correcta con 3 puntos se rechaza, se gastan los 3 reintentos y termina en `None`. Si querés 10 caracteres por punto: `list[Annotated[str, StringConstraints(min_length=10)]]` → ✅ resuelto en spec-03 |
| 3 | ⚪ Opcional | 15, 25 | `min_length = 30` en `resumen` y `ejemplo_practico` | 30 caracteres son unas 5 palabras: es un piso **bajo**, no alto. Se deja como está (o se sube a 40); bajarlo a 10-15 dejaría la validación sin sustancia |
| 4 | 🔵 Comentario | 1-3 | Faltan docstring de archivo y comentario por campo | `AGENTS.md` pide poder leer solo los comentarios. Acá iría el paralelo con Zod → ✅ resuelto en spec-03 |
| 5 | ⚪ Opcional | 6-27 | Espacios alrededor del `=` en los argumentos (`description = "..."`) | PEP 8 pide `description="..."` en argumentos con nombre → ✅ resuelto en spec-03 |

### `src/config.py`
**Qué hace:** lee el `.env` con `pydantic-settings` y expone `settings`, con las keys como `SecretStr`.

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 6 | 🔴 Rompe | 9 | `Literal["openai", "anthropic"]`: **no existe `mock`** | Sin modo falso no se puede probar ni testear sin gastar tokens, y los tests de `SPEC.md` §7 no se pueden correr → ✅ resuelto en spec-05 |
| 7 | 🟡 Mejora | 15 | `temperature: float = 1` | Para extraer datos estructurados conviene `0`: menos invención, menos reintentos → ✅ resuelto en spec-05 |
| 8 | 🟡 Mejora | 20 | `settings = Settings()` se ejecuta al importar | Si falta algo en el `.env`, el error salta en cualquier import con un stacktrace feo en vez de un mensaje claro → ✅ resuelto en spec-05 |
| 9 | 🔵 Comentario | 1-18 | Sin docstring ni comentarios; la `property model_name` no dice para qué está | Es el archivo que más se mira en la defensa del TP → ✅ resuelto en spec-05 |
| 10 | ⚪ Opcional | 11, 13 | Nombres de modelo hardcodeados como default | Están bien como default, pero conviene verificar que existan antes de la entrega |

### `src/prompts/templates.py`
**Qué hace:** arma el `ChatPromptTemplate` con un mensaje *system* y uno *human* con el hueco `{texto}`.

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 11 | 🟡 Mejora | 5-6 | El prompt pide **explicar un concepto**, pero el esquema habla de vulnerabilidades y criticidad | El prompt y el formulario se contradicen: el modelo tiene que inventar criticidad para un concepto teórico. Hay que alinear uno de los dos (ver Preguntas) → ✅ resuelto en spec-04 |
| 12 | 🟡 Mejora | 5 | El *system* no menciona que la salida es estructurada ni cómo elegir la criticidad | Cuanto más claro el *system*, menos reintentos → ✅ resuelto en spec-04 |
| 13 | 🔵 Comentario | 1-8 | Sin docstring ni comentario del hueco `{tema}` | Acá va el paralelo con `${tema}` de JS que pide `AGENTS.md` → ✅ resuelto en spec-04 |
| 14 | ⚪ Opcional | 5 | Faltan tildes y hay "consisa" por "concisa" | Va en el entregable → ✅ resuelto en spec-04 |

### `src/client/llm.py`
**Qué hace:** devuelve el modelo de LangChain según `LLM_PROVIDER`, validando que esté la key.

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 15 | 🔴 Rompe | 6-25 | No hay rama `mock` que devuelva un modelo falso (`RunnableLambda` / `FakeListChatModel`) | Es lo que permite correr y testear gratis. Va junto con el hallazgo 6 → ✅ resuelto en spec-05 |
| 16 | 🟡 Mejora | 25 | El `raise` final es **inalcanzable**: el `Literal` de config ya rechaza cualquier otro valor | No está mal tenerlo, pero conviene un comentario que diga que es una red de seguridad → ✅ resuelto en spec-05 |
| 17 | 🟡 Mejora | 14, 23 | `max_retries=3` es el reintento **de red** del cliente | No es el reintento **por validación** que pide R5: ese es `.with_retry()` sobre la cadena. Son dos cosas distintas y conviene aclararlo en un comentario → ✅ resuelto en spec-05 |
| 18 | 🔵 Comentario | 1-25 | Sin docstring de archivo ni de función | — → ✅ resuelto en spec-05 |

### `src/chains/pipeline.py`
**Qué hace:** arma la cadena LCEL `template | modelo.with_structured_output(RespuestaTecnica)`.

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 19 | 🔴 Rompe | 9 | Falta `.with_retry(stop_after_attempt=3)` | R5 de la consigna. Hoy, si el modelo completa mal el formulario, no reintenta → ✅ resuelto en spec-06 |
| 20 | 🔴 Rompe | — | Falta la función `async def process_text(texto, cadena=None) -> RespuestaTecnica \| None` | R6 y R7: es la función principal que pide el enunciado, con `try/except`, log de éxito y de error y `None` si falla → ✅ resuelto en spec-06 |
| 21 | 🟡 Mejora | 5 | `crear_cadena_prompt()` no acepta un extractor opcional | Sin ese parámetro no se le puede inyectar un modelo falso desde los tests (como un mock en Jest) → ✅ resuelto en spec-06 |
| 22 | 🟡 Mejora | 5 | No declara qué devuelve (`-> Runnable`) | Todas las demás funciones sí tipan → ✅ resuelto en spec-06 |
| 23 | 🔵 Comentario | 1-9 | Sin docstring ni numeración de bloques (`# 1) PROMPT`, `# 2) MODELO`...) | Es el archivo que explica el flujo entero → ✅ resuelto en spec-06 |

### `main.py`
**Qué hace:** corre la cadena con el tema "Inteligencia Artificial" e imprime los campos uno por uno.

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 24 | 🔴 Rompe | 4-5 | Llama a la cadena directo, sin `try/except` | Con la key vencida o sin internet, el script **se cae con stacktrace**. R7 pide log de error y salir limpio → ✅ resuelto en spec-07 |
| 25 | 🟡 Mejora | 7-15 | Imprime campo por campo a mano | El JSON lo pide `SPEC.md` para el **README** (`SPEC.md:78`), no para `main.py` (`SPEC.md:76`). Igual conviene `print(resultado.model_dump_json(indent=2))`: una línea y muestra todo → ✅ resuelto en spec-07 |
| 26 | 🟡 Mejora | 1-3 | Falta línea en blanco entre imports y la función | PEP 8; y ayuda a leerlo → ✅ resuelto en spec-07 |
| 27 | 🔵 Comentario | 1-20 | Sin docstring de archivo ni de `main()` | — → ✅ resuelto en spec-07 |
| 28 | ⚪ Opcional | 10 | `print(f"\nPuntos Clave:")` es una f-string sin huecos | No hace falta la `f` → ✅ resuelto en spec-07 |
| 29 | ⚪ Opcional | 20 | El archivo no termina en salto de línea | — → ✅ resuelto en spec-07 |

### `requeriments.txt`
**Qué hace:** debería listar las dependencias.

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 30 | 🔴 Rompe | 1 | El archivo está guardado en **UTF-16**; `pip install -r` no lo lee | Nadie puede instalar el proyecto. Hay que reescribirlo en UTF-8 → ✅ resuelto en spec-02 |
| 31 | 🔴 Rompe | varias | Aparecen paquetes que no existen o no son del proyecto (`httpcore2`, `httpx2`, `meteorjson`, `langchain-protocol`) | Si el nombre no existe, `pip install` corta ahí y no instala nada → ✅ resuelto en spec-02 |
| 32 | 🟡 Mejora | — | Es un `pip freeze` entero (45 líneas) y falta `pytest` | Mejor las 5 directas: `langchain-openai`, `langchain-anthropic`, `pydantic-settings`, `python-dotenv`, `pytest` → ✅ resuelto en spec-02 |
| 33 | ⚪ Opcional | — | El nombre tiene un error de tipeo: `requeriments` por `requirements` | El `README.md` ya dice `requirements.txt`: hoy no coinciden |

### `README.md`
**Qué hace:** explica cómo instalar y correr... la **pre-entrega 1**.

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 34 | 🔴 Rompe | 1-3 | Describe un "cliente LLM asíncrono con streaming y mock" | No es este proyecto: R10 pide que se pueda seguir el README y que tenga un ejemplo de salida JSON → ✅ resuelto en spec-09 |
| 35 | 🟡 Mejora | 26 | Dice `pip install -r requirements.txt` | El archivo se llama `requeriments.txt` (hallazgo 33) → ✅ resuelto en spec-09 |
| 36 | 🟡 Mejora | 31 | El `.env` de ejemplo tiene `LLM_PROVIDER="mock"` | Hoy `mock` no existe en `config.py`: el README promete algo que el código no acepta → ✅ resuelto en spec-05 (el código ya acepta `mock`; el README se revisa en el paso 9) |

### `tests/`
**Qué hace:** no existe todavía.

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 37 | 🔴 Rompe | — | No existe la carpeta `tests/` ni `pytest.ini` | Los 5 casos de prueba de `SPEC.md` §7 no están cubiertos |

### Varios
| # | Etiqueta | Dónde | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 38 | 🟡 Mejora | `.env` | No tiene la línea `LLM_PROVIDER` | Cae en el default (`anthropic`), así que "cambiar de proveedor" no se puede mostrar sin editar código |
| 39 | 🟡 Mejora | `.gitignore` | Falta `.pytest_cache/` y no termina en salto de línea | — → ✅ resuelto en spec-02 |
| 40 | ⚪ Opcional | raíz | No hay `.env.example` | Sin él, el que clona no sabe qué variables van |
| 41 | 🔴 Rompe | `src/prompts/templates.py:6`, `main.py:5` | El hueco del prompt se llama `{tema}`; `SPEC.md` R2 pide `{texto}` | La verificación de `PLAN.md:110` (`template.invoke({'texto': ...})`) hoy da `KeyError`. Dos salidas: renombrar el hueco (toca 2 líneas) o corregir R2. **Lo decide el autor** → ✅ resuelto en spec-04 |
| 42 | 🟡 Mejora | `kit-revision/` | Es una copia completa del kit (AGENTS, SPEC, PLAN, INFORME, LEEME) y está commiteada | Dos copias del mismo contrato que se van a desincronizar. `AGENTS.md` regla 7: se anota, no se mueve. Borrarla o dejarla lo decide el autor → ✅ resuelto en spec-11 (se borraron `kit-revision/`, `LEEME.md` y las skills viejas) |

## Lo que está bien y no hay que tocar

- La **estructura de carpetas** (`src/config.py`, `src/schemas/`, `src/prompts/`, `src/client/`, `src/chains/`):
  está mejor separada que el plan original de la cátedra. Se respeta tal cual.
- Las **keys como `SecretStr`** y leídas solo desde `config.py`: R8 cumplido, bien resuelto.
- El chequeo de key faltante **antes** de crear el cliente, con un mensaje claro en español.
- `with_structured_output(RespuestaTecnica)` y la cadena con el pipe LCEL: es exactamente lo que pide la consigna.
- La `property model_name`: evita repetir el `if` del proveedor en cada lado.
- Los nombres de todo (`RespuestaTecnica`, `obtener_modelo`, `crear_cadena_prompt`, `template`) son claros
  y en español: no se renombra ninguno.

## Decisiones del autor

(acá van las tres respuestas, ya decididas, antes de escribir `specs/spec-03.md`)

1. **¿El proyecto explica conceptos o analiza logs?** El prompt pide explicar un concepto y el esquema habla
   de vulnerabilidad y criticidad. ¿Alineamos el prompt al esquema (analizar un texto técnico) o el esquema al
   prompt (explicar un tema)? De esto depende la mitad de los cambios.
2. **¿La consigna pide los 5 campos** (`tecnologias`, `nivel_de_criticidad`, `resumen`, `puntos_clave`,
   `ejemplo_practico`) o solo los 3 del enunciado original? Si son 3, hay 2 campos de más que complican la validación.
3. **¿Puedo renombrar `requeriments.txt` a `requirements.txt`?** Es un archivo tuyo y el README ya usa el
   nombre correcto, pero no lo toco sin tu OK.

## Orden sugerido de arreglo

1. **Hallazgos 30-31** · `requeriments.txt` en UTF-8 y sin paquetes inexistentes → sin esto no se puede ni instalar.
2. **Hallazgos 1-2** · las validaciones de Pydantic v1 → es el corazón de la consigna.
3. **Hallazgos 6 y 15** · el modo `mock` en config y en el cliente → habilita probar y testear gratis.
4. **Hallazgos 19-20** · `.with_retry()` y la función async con logs → los requisitos R5, R6 y R7.
5. **Hallazgos 24-25** · `main.py` con `try/except` y salida en JSON.
6. **Hallazgo 37** · los tests (`@testear`).
7. **Hallazgos 34-36** · el README de la pre-entrega 2.
8. **Hallazgos 4, 9, 13, 18, 23, 27** · la pasada de comentarios en todos los archivos tocados.
9. Lo ⚪ opcional, si queda tiempo.
