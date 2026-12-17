---
name: auditar
description: Lee todo el código escrito a mano y escribe INFORME.md con los hallazgos clasificados, sin modificar ningún archivo. Usar una sola vez, antes de @spec-hallazgo.
---

# Auditar el código escrito a mano

Tu trabajo es **leer y entender** el código que ya existe y escribir `INFORME.md`.
**No modifiques ningún archivo de código.** Solo escribís `INFORME.md`.

1. Leé `AGENTS.md` completo y, si existen, `SPEC.md` y `PLAN.md`.
2. Listá la carpeta de verdad (ignorando `.venv/`, `__pycache__/`, `.git/`) y leé **todos** los archivos
   de código y de configuración. No supongas que están los que dice `PLAN.md`: mandá lo que hay.
3. Para cada archivo, antes de juzgar nada, escribí **qué hace** en 1 o 2 líneas. Si no lo entendés,
   decilo y preguntá en vez de adivinar.
4. Revisá en el orden de la sección "Cómo revisar el código" de `AGENTS.md`:
   funciona → cumple la consigna → se entiende → está comentado → sobra algo → falta algo.
5. Escribí `INFORME.md` con esta plantilla:

```markdown
# INFORME de revisión · <fecha>

## Resumen en 5 líneas
Qué está bien, qué hay que arreglar sí o sí, y cuánto trabajo es.

## Semáforo por requisito
| Requisito de SPEC.md | Estado | Dónde |
|---|---|---|
| R1 Esquema con validación | ✅ / ⚠️ / ❌ | `archivo:línea` |

## Hallazgos por archivo

### `ruta/al/archivo.py`
**Qué hace:** 1 o 2 líneas.

| # | Etiqueta | Línea | Qué pasa | Por qué importa | Qué propongo |
|---|---|---|---|---|---|
| 1 | 🔴 Rompe | 12 | ... | ... | ... |

## Lo que está bien y no hay que tocar
Lista corta. Importa tanto como los errores: evita que después se cambie por gusto.

## Preguntas para el autor
Máximo 3, cortas, sobre lo que no se entiende o puede tener dos lecturas.

## Orden sugerido de arreglo
Lista numerada: primero lo que rompe, después lo que se entiende mal, al final lo opcional.
```

6. Clasificá **todos** los hallazgos con las etiquetas de `AGENTS.md` (🔴 🟡 🔵 ⚪). Sin etiqueta no vale.
7. No propongas reescrituras grandes: para cada hallazgo, el **cambio más chico** que lo resuelve.
8. Al terminar, mostrá el semáforo y el orden sugerido, y decí:
   **"Revisá el informe. Cuando estés de acuerdo, corré `@plan-revision` (o `@spec-hallazgo 1` si ya está el plan)."**
   Pará ahí: no toques código.
9. Sugerí el commit, sin hacerlo: `git add INFORME.md` y
   `git commit -m "docs: informe de revisión del pipeline"`.
