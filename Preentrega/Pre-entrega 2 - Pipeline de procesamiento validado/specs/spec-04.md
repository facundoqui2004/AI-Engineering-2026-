# spec-04 · El prompt (`src/prompts/templates.py`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 4 · **Archivos que toca:** `src/prompts/templates.py` y `main.py` (solo línea 5) · **Requisitos de SPEC.md:** R2, R9

## Qué hace hoy este código

`src/prompts/templates.py` arma `template`, un `ChatPromptTemplate` con dos mensajes: uno `system` con las
instrucciones ("explicá el concepto solicitado...") y uno `human` con el hueco `{tema}`. `main.py` invoca ese
template con `{"tema": "Inteligencia Artificial"}`.

## Comprobación hecha (no supuesta)

```
template.invoke({'texto': 'Redis no responde'})  -> KeyError: "missing variables {'tema'}. Expected: ['tema'] Received: ['texto']"
template.invoke({'tema': 'Redis no responde'})   -> 2 mensajes: SystemMessage (instrucciones) + HumanMessage ("Explicame el siguiente concepto: Redis no responde")
```

## Hallazgos

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🔴 Rompe | `src/prompts/templates.py:6` y `main.py:5` | El hueco se llama `{tema}`; `SPEC.md` R2 y `PLAN.md:110` piden `{texto}` | La verificación del paso falla hoy con `KeyError` (probado). Además `main.py:5` pasa `"tema"`, así que si se cambia solo el prompt, el script se rompe |
| 2 | 🟡 Mejora | `src/prompts/templates.py:5-6` | El prompt pide **explicar un concepto** y el esquema del paso 3 pide **analizar un problema** (tecnologías, criticidad, puntos clave...) | Prompt y formulario se contradicen (INFORME 11): el modelo tiene que inventar criticidad para una explicación teórica |
| 3 | 🟡 Mejora | `src/prompts/templates.py:5` | El `system` no dice cuáles son los campos ni cómo elegir la criticidad | Con instrucciones claras el modelo acierta más y se gastan menos reintentos (INFORME 12) |
| 4 | 🔵 Comentario | `src/prompts/templates.py:1-8` | Sin docstring de archivo ni comentario del hueco `{tema}` | R9/`AGENTS.md`: falta explicar qué es la plantilla y que `{texto}` es como `${texto}` en JS |
| 5 | ⚪ Opcional | `src/prompts/templates.py:5-7` | Faltan tildes, "consisa" por "concisa", "Explica" con mayúscula después de la coma, espacio sobrante al final de la línea 5 y la lista está mal indentada | Va en el entregable (INFORME 14); se arregla de paso al reescribir esos renglones |

## Cambios propuestos

### 1 · Renombrar el hueco `{tema}` → `{texto}` (obligatorio; cambia un nombre tuyo, fila propia)

En `src/prompts/templates.py`:

```diff
-    ("human", "Explicame el siguiente concepto: {tema}"),
+        ("human", "Analizá este texto técnico: {texto}"),
```

Y en `main.py:5` (el que llama a la plantilla, para que no de `KeyError`):

```diff
-    resultado = await cadena.ainvoke({"tema": "Inteligencia Artificial"})
+    resultado = await cadena.ainvoke({"texto": "Inteligencia Artificial"})
```

**Por qué:** `SPEC.md` R2 y `PLAN.md:110` nombran el hueco `{texto}` y la verificación de hoy da `KeyError`.
**Para qué:** que `template.invoke({'texto': ...})` funcione y que `python main.py` siga andando.
*(Si preferís dejar `{tema}` y corregir `SPEC.md` R2, esta fila se rechaza; avisame porque cambia el comando de verificación del paso.)*

### 2, 3, 4 y 5 · Prompt alineado al esquema, comentarios y tildes (mejoras)

```diff
-from langchain_core.prompts import ChatPromptTemplate
+"""El prompt que se le manda al modelo: instrucciones (system) y texto a analizar (human).
+
+Es el primer paso del flujo: texto → prompt → modelo → RespuestaTecnica.
+"""
+
+from langchain_core.prompts import ChatPromptTemplate

-template = ChatPromptTemplate.from_messages(
+# {texto} es un hueco que se completa al invocar la plantilla (como `${texto}` en JS).
+template = ChatPromptTemplate.from_messages(
     [
-    ("system", "Sos un asistente tecnico en Ingenieria de Software e IA, Explica el concepto solicitado de manera clara, precisa y consisa, en el formato estructurado requerido"), 
-    ("human", "Explicame el siguiente concepto: {tema}"),
+        (
+            "system",
+            "Sos un asistente técnico en Ingeniería de Software e IA. "
+            "Analizá el texto técnico que te paso y respondé en el formato estructurado pedido: "
+            "tecnologías, nivel de criticidad (bajo, medio o alto), resumen, puntos clave y ejemplo práctico. "
+            "Sé claro, preciso y conciso.",
+        ),
+        ("human", "Analizá este texto técnico: {texto}"),
     ]
 )
```

**Por qué:** el prompt debe pedir lo mismo que el formulario, con la criticidad explicada; y faltan los comentarios.
**Para qué:** alinear prompt y esquema (R2/R4), bajar reintentos y cumplir R9 con el paralelo `${texto}` de JS.

> **Alternativa si decidís que el proyecto "explica conceptos" (pregunta 1 de INFORME):** el `human` quedaría
> `"Explicame el siguiente concepto: {texto}"` y el `system` `"Sos un asistente técnico en Ingeniería de Software e IA. Explicá el concepto solicitado de manera clara, precisa y concisa, en el formato estructurado pedido."`
> En ese caso el esquema (paso 3, ya cerrado) habría que revisarlo en otra spec. **Por defecto se propone alinear el prompt al esquema** (analizar un texto técnico), que es lo que dice `SPEC.md` §1 ("texto técnico → análisis validado").

## Lo que NO se toca en este paso

- **No se cambia** el nombre `template` ni el archivo `src/prompts/templates.py`.
- **No se cambia el esquema** (`src/schemas/models.py`) ni sus `description`: el paso 3 ya está cerrado.
- **De `main.py` solo cambia la clave `"tema"` por `"texto"` en la línea 5**: el texto de ejemplo "Inteligencia Artificial", la salida y el `try/except` se revisan en el paso 7.
- **No se tocan** `src/config.py`, `src/client/llm.py`, `src/chains/pipeline.py`, `README.md` ni `INFORME.md`.
- **No se agregan** variables de plantilla nuevas (`{...}`), ni mensajes extra, ni dependencias.

## Criterios de aceptación

- [x] En `src/prompts/templates.py` el único hueco es `{texto}`; ya no aparece `{tema}`.
- [x] `main.py:5` invoca con `{"texto": "Inteligencia Artificial"}` (misma clave que el hueco).
- [x] `template.invoke({'texto': 'Redis no responde'}).to_string()` muestra **2 mensajes**: uno de system con las instrucciones y uno human con "Redis no responde".
- [x] El mensaje `system` pide analizar un texto técnico, menciona los 5 campos del esquema y los valores `bajo`, `medio` o `alto` de la criticidad; sin "consisa" ni faltas de tilde.
- [x] `src/prompts/templates.py` tiene docstring de archivo y comentario del hueco `{texto}` con el paralelo `${texto}` de JS (`AGENTS.md`).
- [x] La verificación del paso: `python -c "from src.prompts.templates import template; print(template.invoke({'texto':'Redis no responde'}).to_string())"` → muestra los 2 mensajes.
- [x] El código sigue teniendo los **mismos nombres** de la tabla de `PLAN.md` (`template`, `RespuestaTecnica`, `Settings`, `settings`, `obtener_modelo`, `crear_cadena_prompt`, `main`).
- [x] No se agregaron dependencias, clases ni archivos que la spec no pida.

## Commit sugerido

```bash
git add src/prompts/templates.py main.py specs/spec-04.md PLAN.md INFORME.md
git commit -m "Preentrega 2 : Versión 1 | Post: prompt con hueco {tema} y explicando conceptos | Now: hueco {texto}, prompt alineado al esquema y comentado (spec-04)"
```

**Descripción:** el hueco de `template` pasó a `{texto}` (y `main.py:5` invoca con esa clave); el mensaje
`system` ahora pide analizar un texto técnico y nombra los campos y la criticidad; se corrigieron tildes,
"consisa" y la indentación, y se agregaron docstring de archivo y comentario del hueco con `${texto}` de JS.
