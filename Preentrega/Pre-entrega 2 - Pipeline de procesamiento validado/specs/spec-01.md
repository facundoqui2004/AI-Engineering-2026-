# spec-01 · Auditoría general (sin tocar nada)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 1 · **Archivos que toca:** `INFORME.md` (ninguno de código) · **Requisitos de SPEC.md:** R1, R2, R9

## Qué hace hoy este código

`INFORME.md` ya existe: resume el estado en 5 líneas, pone un semáforo por requisito (R1-R10) y lista 40
hallazgos agrupados por archivo, con etiqueta, línea y motivo. El código no se tocó: este paso solo audita.

## Hallazgos

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🔴 Rompe | `INFORME.md:34` | El hallazgo 1 dice que `min_items=1` "se ignora" y que la lista vacía pasa | Es falso: probado con el `.venv` (pydantic 2.14.4), la lista vacía **sí** da `ValidationError`. El paso 3 arrancaría con un diagnóstico equivocado |
| 2 | 🔴 Rompe | `INFORME.md:35` | El hallazgo 2 dice que `StringConstraints(min_length=10)` sobre la lista "no valida nada" | Es al revés: en 2.14 exige **10 items como mínimo** (probado: 3 puntos → `ValidationError`). Una respuesta correcta y corta se rechaza, gasta los 3 reintentos y termina en `None` |
| 3 | 🔴 Rompe | `INFORME.md:7-8` | El resumen repite ese diagnóstico ("dos validaciones que no están validando nada") | Es la primera frase del informe y de ahí salen todas las decisiones siguientes |
| 4 | 🟡 Mejora | `INFORME.md:17` | Marca R2 ✅, pero el hueco del prompt es `{tema}` y `SPEC.md` R2 pide `{texto}` | La verificación de `PLAN.md:110` (`template.invoke({'texto': ...})`) hoy da `KeyError`. La auditoría no lo vio |
| 5 | 🟡 Mejora | `INFORME.md:36` | El hallazgo 3 propone bajar `min_length` de 30 a 10-15 | 30 caracteres son ~5 palabras: es un piso **bajo**, no alto. Bajarlo deja la validación sin sustancia |
| 6 | 🟡 Mejora | `INFORME.md:88` | El hallazgo 25 justifica imprimir JSON en `main.py` diciendo que "SPEC.md lo pide" | El JSON lo pide para el **README** (`SPEC.md:78`); para `main.py` solo dice "imprime el resultado" (`SPEC.md:76`). Es mejora, no requisito |
| 7 | 🟡 Mejora | `INFORME.md` (falta) | No hay ningún hallazgo sobre `kit-revision/`, una copia completa del kit (AGENTS, SPEC, PLAN, INFORME, LEEME) commiteada en la raíz | Dos copias del mismo contrato se van a desincronizar. `AGENTS.md` regla 7: se anota como hallazgo, no se mueve |
| 8 | 🟡 Mejora | `INFORME.md:113-119` | `tests/` no tiene su sección: aparece como hallazgo 37 dentro de "Varios" | La verificación del paso pide "un hallazgo por archivo de `SPEC.md` §6"; así es difícil de comprobar |
| 9 | 🟡 Mejora | `INFORME.md:132-140` | Quedan 3 preguntas abiertas sin respuesta ni valor por defecto | Los pasos 3, 4, 6 y 9 dependen de ellas: sin respuesta, la spec siguiente tendría que inventar |
| 10 | ⚪ Opcional | `INFORME.md:24` | Dice "ningún archivo tiene docstring de archivo" | `src/schemas/models.py:5` tiene docstring **de clase**. La frase es verdad para docstrings de archivo, pero conviene aclararlo |

### Comprobación de los hallazgos 1 y 2 (hecha, no supuesta)

```
.\.venv\Scripts\python.exe -c "from src.schemas.models import RespuestaTecnica; ..."
RespuestaTecnica(tecnologias=[], ...)   → ValidationError "List should have at least 1 item"  (y aviso de deprecación)
puntos_clave=['uno','dos','tres']       → ValidationError "List should have at least 10 items"
puntos_clave=['abc']*10                 → PASA
nivel_de_criticidad='critico'           → ValidationError "Input should be 'bajo', 'medio' or 'alto'"
```

## Cambios propuestos

### 1 y 3 · Corregir el hallazgo 1 y el resumen (obligatorio)

```diff
- | 1 | 🔴 Rompe | 8 y 22 | `min_items = 1` es sintaxis de **Pydantic v1**. En v2 (tenés 2.14) se ignora y solo tira un aviso | La lista vacía **pasa igual**: el requisito central de la consigna (validación real) no se cumple. Va `min_length=1` |
+ | 1 | 🟡 Mejora | 8 y 22 | `min_items = 1` es el nombre viejo de Pydantic v1. En 2.14 **todavía valida**, pero avisa (`PydanticDeprecatedSince20`) y se saca en v3 | La lista vacía **sí** da `ValidationError` (probado). Lo que molesta es el aviso y la bomba a futuro. Va `min_length=1` |
```

```diff
- no hay tests. Además hay dos
- validaciones de Pydantic que **no están validando nada** porque usan la sintaxis de Pydantic v1.
+ no hay tests. Además hay una validación de Pydantic que valida **de más** (`puntos_clave` exige 10 puntos)
+ y otra con el nombre viejo (`min_items`, que sigue andando pero está deprecado).
```

**Por qué:** el informe tiene que describir lo que pasa de verdad. **Para qué:** que el paso 3 arregle el problema real y no uno inventado.

### 2 · Corregir el hallazgo 2 (obligatorio)

```diff
- | 2 | 🔴 Rompe | 20 | `Annotated[list[str], StringConstraints(min_length=10)]` aplica una restricción **de texto a una lista** | No valida nada. Si querés 10 caracteres por punto: `list[Annotated[str, StringConstraints(min_length=10)]]` |
+ | 2 | 🔴 Rompe | 20 | `Annotated[list[str], StringConstraints(min_length=10)]` en 2.14 se aplica a la **lista**: exige **10 puntos como mínimo** (probado: 3 puntos → `ValidationError`) | Valida **de más**: una respuesta correcta con 3 puntos se rechaza, se gastan los 3 reintentos y termina en `None`. Si querés 10 caracteres por punto: `list[Annotated[str, StringConstraints(min_length=10)]]` |
```

**Por qué:** la etiqueta 🔴 se mantiene, pero por otro motivo. **Para qué:** que el arreglo del paso 3 apunte a "exige demasiados puntos", no a "no valida nada".

### 4 · El hueco `{tema}` (mejora)

```diff
- | R2 Prompt con *system* + *human* y hueco | ✅ | `src/prompts/templates.py:3-8` |
+ | R2 Prompt con *system* + *human* y hueco | ⚠️ | `src/prompts/templates.py:3-8`: el hueco se llama `{tema}` y `SPEC.md` R2 pide `{texto}` (hallazgo 41) |
```

Y al final de la tabla "Varios":

```diff
  | 40 | ⚪ Opcional | raíz | No hay `.env.example` | Sin él, el que clona no sabe qué variables van |
+ | 41 | 🔴 Rompe | `src/prompts/templates.py:6`, `main.py:5` | El hueco del prompt se llama `{tema}`; `SPEC.md` R2 pide `{texto}` | La verificación de `PLAN.md:110` (`template.invoke({'texto': ...})`) hoy da `KeyError`. Dos salidas: renombrar el hueco (toca 2 líneas) o corregir R2. **Lo decide el autor** |
```

**Por qué:** hoy el contrato dice una cosa y el código otra. **Para qué:** que el paso 4 no falle en su propia verificación.
*(Se numera 41 al final para no renumerar los 40 que ya existen. Si preferís renumerar todo, decilo y va en su propia fila.)*

### 5 · El hallazgo 3 (opcional)

```diff
- | 3 | 🟡 Mejora | 15, 25 | `min_length = 30` en `resumen` y `ejemplo_practico` | Es un piso bastante alto: si el modelo contesta bien pero corto, falla la validación y gasta reintentos. 10-15 alcanza |
+ | 3 | ⚪ Opcional | 15, 25 | `min_length = 30` en `resumen` y `ejemplo_practico` | 30 caracteres son unas 5 palabras: es un piso **bajo**, no alto. Se deja como está (o se sube a 40); bajarlo a 10-15 dejaría la validación sin sustancia |
```

**Por qué:** bajar una validación correcta es empeorarla. **Para qué:** no perder tiempo del paso 3 en un cambio que no suma.

### 6 · La justificación del hallazgo 25 (opcional)

```diff
- | 25 | 🟡 Mejora | 7-15 | Imprime campo por campo a mano | `SPEC.md` pide un ejemplo de salida **en JSON**: `print(resultado.model_dump_json(indent=2))` es una línea y muestra todo |
+ | 25 | 🟡 Mejora | 7-15 | Imprime campo por campo a mano | El JSON lo pide `SPEC.md` para el **README** (`SPEC.md:78`), no para `main.py` (`SPEC.md:76`). Igual conviene `print(resultado.model_dump_json(indent=2))`: una línea y muestra todo |
```

**Por qué:** el paso 7 no puede decir "rompe la consigna" si el JSON no es requisito de `main.py`. **Para qué:** etiquetar bien lo obligatorio y lo opcional.

### 7 · `kit-revision/` (mejora)

```diff
  | 41 | 🔴 Rompe | `src/prompts/templates.py:6`, `main.py:5` | El hueco del prompt se llama `{tema}` ... |
+ | 42 | 🟡 Mejora | `kit-revision/` | Es una copia completa del kit (AGENTS, SPEC, PLAN, INFORME, LEEME) y está commiteada | Dos copias del mismo contrato que se van a desincronizar. `AGENTS.md` regla 7: se anota, no se mueve. Borrarla o dejarla lo decide el autor |
```

**Por qué:** la estructura del repo también se audita. **Para qué:** decidir con la información a la vista, no descubrirlo en el paso 10.

### 8 · `tests/` con su propia sección (mejora)

```diff
+ ### `tests/`
+ **Qué hace:** no existe todavía.
+
+ | # | Etiqueta | Línea | Qué pasa | Por qué importa |
+ |---|---|---|---|---|
+ | 37 | 🔴 Rompe | — | No existe la carpeta `tests/` ni `pytest.ini` | Los 5 casos de prueba de `SPEC.md` §7 no están cubiertos |
+
  ### Varios
  | # | Etiqueta | Dónde | Qué pasa | Por qué importa |
  |---|---|---|---|---|
- | 37 | 🔴 Rompe | `tests/` | No existe la carpeta de tests ni `pytest.ini` | Los 5 casos de prueba de `SPEC.md` §7 no están cubiertos |
  | 38 | 🟡 Mejora | `.env` | No tiene la línea `LLM_PROVIDER` | ... |
```

**Por qué:** `tests/` es un archivo más en `SPEC.md` §6. **Para qué:** que la verificación del paso se pueda hacer mirando el índice.

### 9 · Las preguntas abiertas (mejora)

```diff
- ## Preguntas para el autor
+ ## Decisiones del autor
+ (acá van las tres respuestas, ya decididas, antes de escribir `specs/spec-03.md`)
```

**Por qué:** una pregunta sin respuesta deja el paso siguiente bloqueado. **Para qué:** que el contrato quede cerrado y no se inventen decisiones.

### 10 · Precisión del semáforo R9 (opcional)

```diff
- | R9 Comentarios según `AGENTS.md` | ❌ | ningún archivo tiene docstring de archivo |
+ | R9 Comentarios según `AGENTS.md` | ❌ | ningún archivo tiene docstring **de archivo** (`models.py:5` solo tiene uno de clase) |
```

**Por qué:** el diagnóstico es correcto pero se lee como "no hay ningún docstring". **Para qué:** evitar una discusión en la defensa del TP.

## Lo que NO se toca en este paso

- **Ningún archivo de código.** `src/…`, `main.py`, `requeriments.txt`, `README.md` y `.gitignore` quedan igual: se arreglan en los pasos 2 a 9.
- **Los hallazgos del código** (mock, `.with_retry()`, función async, `main.py`, README, tests) no se resuelven acá: solo se corrige **cómo los describe** el informe.
- **`.env` y `.venv/`**: no se tocan ni para leer valores.
- **`kit-revision/`**: no se borra ni se mueve (hallazgo 42). Solo se anota.
- **`SPEC.md`, `PLAN.md` y `AGENTS.md`**: no se editan en este paso. Si hay que cambiar R2 (por `{texto}`/`{tema}`), va como spec del paso 4.

## Criterios de aceptación

- [x] `INFORME.md` tiene al menos un hallazgo por cada archivo de `SPEC.md` §6: `main.py`, `src/config.py`, `src/schemas/models.py`, `src/prompts/templates.py`, `src/client/llm.py`, `src/chains/pipeline.py`, `tests/`, `README.md`.
- [x] Los hallazgos 1 y 2 describen lo que pasa de verdad en pydantic 2.14.4 (lista vacía → `ValidationError`; 3 puntos → `ValidationError` por mínimo de 10).
- [x] El resumen de 5 líneas ya no dice que las validaciones "no validan nada".
- [x] El semáforo de R2 queda en ⚠️ y apunta al hallazgo del hueco `{tema}`.
- [x] Existe un hallazgo sobre `kit-revision/`.
- [x] `tests/` tiene su propia sección y ya no está dentro de "Varios".
- [x] No se modificó ni un archivo de código en este paso.
- [x] La verificación del paso: `INFORME.md` existe y tiene al menos un hallazgo por archivo de `SPEC.md` §6 → ✅.
- [x] El código sigue teniendo los **mismos nombres** de la tabla de `PLAN.md` (`Settings`, `settings`, `RespuestaTecnica`, `template`, `obtener_modelo`, `crear_cadena_prompt`, `main`).
- [x] No se agregaron dependencias, clases ni archivos que la spec no pida.

## Commit sugerido

```bash
git add INFORME.md specs/spec-01.md PLAN.md
git commit -m "Preentrega 2 : Versión 1 | Post: INFORME.md con 2 hallazgos falsos de Pydantic y sin el hueco {tema} | Now: INFORME.md corregido contra pydantic 2.14.4, R2 en ⚠️, hallazgos 41 y 42 y sección tests (spec-01)"
```

**Descripción:** se corrigió `INFORME.md` para que describa lo que pasa de verdad: `min_items=1` valida
(deprecado) y `StringConstraints(min_length=10)` sobre la lista exige 10 items. Se marcó R2 en ⚠️ por el
hueco `{tema}` vs `{texto}`, se agregaron los hallazgos 41 y 42 y `tests/` tiene su propia sección.
No se tocó código.
