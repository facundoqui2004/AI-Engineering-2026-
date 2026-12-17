# spec-03 · El formulario (`src/schemas/models.py`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 3 · **Archivos que toca:** `src/schemas/models.py` · **Requisitos de SPEC.md:** R1, R9

## Qué hace hoy este código

`src/schemas/models.py` define `RespuestaTecnica`, el formulario Pydantic con 5 campos que el modelo tiene que
completar: `tecnologias`, `nivel_de_criticidad`, `resumen`, `puntos_clave` y `ejemplo_practico`. Cada campo tiene
su `Field` con descripción y reglas. No hay comentarios de archivo ni por campo.

## Hallazgos

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🔴 Rompe | `src/schemas/models.py:20` | `puntos_clave: Annotated[list[str], StringConstraints(min_length=10)]`: en pydantic 2.14 esa restricción se aplica a la **lista**, así que exige **10 puntos como mínimo** (probado: 3 puntos → `ValidationError "List should have at least 10 items"`) | Valida **de más**: una respuesta correcta con 3-5 puntos se rechaza, se gastan los reintentos y termina en `None`. El test 5 de `SPEC.md` §7 (lista vacía) también falla por el motivo equivocado |
| 2 | 🟡 Mejora | `src/schemas/models.py:8,22` | `min_items = 1` es el nombre viejo de Pydantic v1; en 2.14 valida igual pero tira `PydanticDeprecatedSince20` (se saca en v3) | Hoy funciona, pero ensucia la salida con avisos y en la próxima versión deja de andar. Va `min_length=1` |
| 3 | 🔵 Comentario | `src/schemas/models.py:1-28` | Falta docstring de archivo y una línea de comentario por campo; no hay ningún paralelo con Zod que pide `AGENTS.md` (`PLAN.md` paso 3 lo pide explícitamente) | R9: leyendo solo los comentarios tiene que entenderse qué es cada campo y qué regla tiene |
| 4 | ⚪ Opcional | `src/schemas/models.py:7,8,12,16,17,21,22,26,27` | Espacios alrededor del `=` en argumentos con nombre (`description = "..."`, `min_length = 30`) | PEP 8 pide `description="..."`; prolijidad, no cambia nada |

## Cambios propuestos

### 1 y 2 · Validaciones (obligatorio)

Se saca `StringConstraints` de `puntos_clave` (queda solo "lista no vacía") y se cambia `min_items` por `min_length` en las dos listas:

```diff
-from typing import Annotated, Literal
-from pydantic import BaseModel, Field, StringConstraints
+from typing import Literal
+from pydantic import BaseModel, Field

 class RespuestaTecnica(BaseModel):
     """Esquema estructurado para la respuesta técnica del LLM."""
     tecnologias: list[str] = Field(
         description = "Lista de tecnologías relevantes identificadas en el texto.",
-        min_items = 1,
+        min_length = 1,
     )
...
-    puntos_clave: Annotated[list[str], StringConstraints(min_length=10)] = Field(
+    puntos_clave: list[str] = Field(
         description = "Lista de puntos clave que destacan los aspectos más importantes del problema.",
-        min_items = 1,
+        min_length = 1,
     )
```

**Por qué:** hoy `puntos_clave` exige 10 elementos y `min_items` está deprecado.
**Para qué:** que una respuesta válida con 2-5 puntos pase, que la lista vacía falle (R1) y que desaparezcan los avisos al importar.

> **Alternativa B (si tu intención era "cada punto de al menos 10 caracteres", no "al menos 10 puntos"):** en vez de la línea `+    puntos_clave: list[str] = Field(`, quedaría
> `puntos_clave: list[Annotated[str, StringConstraints(min_length=10)]] = Field(` y se **mantienen** los imports `Annotated` y `StringConstraints`.
> Ojo: con B, un punto corto como `"Usa TLS"` (7 caracteres) también se rechaza y gasta reintentos.
> **Por defecto se propone A (más simple y menos estricta).** Decime si preferís B antes de aprobar.

### 3 · Comentarios (R9 / `PLAN.md` paso 3)

```diff
+"""El formulario que completa el modelo: define `RespuestaTecnica`.
+
+Está al final del flujo: texto → prompt → modelo → RespuestaTecnica.
+En TypeScript sería un esquema de Zod: define la forma de los datos y los valida.
+"""
+
+# Literal: el campo solo acepta uno de los textos permitidos.
 from typing import Literal
+# BaseModel: clase base de Pydantic. Field: reglas y descripción de cada campo.
 from pydantic import BaseModel, Field

+# El modelo devuelve los 5 campos ya validados; si falta o sobra algo, Pydantic tira ValidationError.
 class RespuestaTecnica(BaseModel):
     """Esquema estructurado para la respuesta técnica del LLM."""
+
+    # Tecnologías relevantes: la lista no puede venir vacía (en una lista, min_length = cantidad de items).
     tecnologias: list[str] = Field(
...
     )

+    # Criticidad: Literal limita a "bajo", "medio" o "alto" (como z.enum en Zod).
     nivel_de_criticidad: Literal["bajo", "medio", "alto"] = Field(
...
     )

+    # Resumen: texto de al menos 30 caracteres (unas 5 palabras).
     resumen: str = Field(
...
     )

+    # Puntos clave: la lista no puede venir vacía.
     puntos_clave: list[str] = Field(
...
     )

+    # Ejemplo práctico: texto de al menos 30 caracteres.
     ejemplo_practico: str = Field(
...
     )
```

**Por qué:** los comentarios son parte del entregable y hoy no está el de archivo ni los de campo.
**Para qué:** cumplir R9 y poder explicar el esquema leyendo solo los comentarios.

### 4 · Espacios en argumentos (opcional)

```diff
-        description = "Lista de tecnologías relevantes identificadas en el texto.",
+        description="Lista de tecnologías relevantes identificadas en el texto.",
-        min_length = 1,
+        min_length=1,
```
(igual en las líneas 12, 16, 17, 21, 22, 26 y 27)

**Por qué:** PEP 8 no pone espacios alrededor del `=` en argumentos con nombre.
**Para qué:** prolijidad; se puede rechazar sin afectar el resto.

## Lo que NO se toca en este paso

- **Los 5 campos se quedan** (`tecnologias`, `nivel_de_criticidad`, `resumen`, `puntos_clave`, `ejemplo_practico`). Si después decidís que son solo 3, borrar campos va en su propia spec (regla 7 de `AGENTS.md`).
- **`min_length = 30` en `resumen` y `ejemplo_practico` se deja igual**: 30 caracteres son un piso bajo, no se baja a 10-15.
- **No se cambian las `description`** ni se alinea el texto del esquema con el prompt (eso es el paso 4: `src/prompts/templates.py`).
- **No se tocan** `src/config.py`, `src/prompts/`, `src/client/`, `src/chains/`, `main.py`, `README.md` ni `INFORME.md`.
- **No se agregan** validadores nuevos (`@field_validator`, `model_validator`), ni campos, ni clases.

## Criterios de aceptación

- [x] `RespuestaTecnica` con `tecnologias=[]` → `ValidationError`.
- [x] `RespuestaTecnica` con `nivel_de_criticidad="critico"` → `ValidationError` (solo valen `bajo`, `medio`, `alto`).
- [x] `RespuestaTecnica` con `puntos_clave=[]` → `ValidationError`.
- [x] `RespuestaTecnica` con `puntos_clave=["uno", "dos", "tres"]` (3 puntos cortos) → **pasa** (hoy falla).
- [x] Importar `src.schemas.models` no tira avisos de deprecación por `min_items` y en el archivo no aparece `min_items`.
- [x] `resumen` y `ejemplo_practico` siguen con `min_length=30`.
- [x] La verificación del paso: `python -c "from src.schemas.models import RespuestaTecnica; RespuestaTecnica(tecnologias=['redis'], nivel_de_criticidad='critico', resumen='x'*40, puntos_clave=['uno'], ejemplo_practico='y'*40)"` → `ValidationError` por `nivel_de_criticidad`.
- [x] El código sigue teniendo los **mismos nombres** de la tabla de `PLAN.md`: `RespuestaTecnica` y sus 5 campos (`Settings`, `settings`, `template`, `obtener_modelo`, `crear_cadena_prompt`, `main` no se tocan).
- [x] Cada bloque tocado tiene su comentario en español simple (`AGENTS.md`): docstring de archivo, comentario de cada campo y paralelo con Zod.
- [x] No se agregaron dependencias, clases ni archivos que la spec no pida; no quedaron imports sin usar (`Annotated`, `StringConstraints` si se elige la opción A).

## Commit sugerido

```bash
git add src/schemas/models.py specs/spec-03.md PLAN.md INFORME.md
git commit -m "Preentrega 2 : Versión 1 | Post: puntos_clave exigía 10 items y min_items deprecado | Now: puntos_clave lista no vacía con min_length, min_items reemplazado y comentarios del esquema (spec-03)"
```

**Descripción:** se corrigió la validación de `puntos_clave` (ahora `list[str]` con `min_length=1`: la lista
vacía falla y una lista corta de puntos pasa) y se cambió `min_items` por `min_length` en las dos listas.
Se agregaron docstring de archivo, comentario por campo, paralelo con Zod y espacios PEP 8 en los argumentos.
