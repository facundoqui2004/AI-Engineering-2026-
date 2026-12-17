---
name: spec-hallazgo
description: Escribe la spec numerada (specs/spec-NN.md) de UN paso de revisión de PLAN.md con los hallazgos del código, las mejoras propuestas y sus criterios de aceptación, para que yo la apruebe antes de tocar nada. Usar como "@spec-hallazgo 1" o "@spec-hallazgo siguiente".
---

# Spec de un paso de revisión

Tu trabajo es escribir **una** spec chica para **un** paso del plan. **No escribas ni modifiques código.**

1. Leé `SPEC.md`, `PLAN.md`, `AGENTS.md` y, si existe, `INFORME.md`, completos.
   Si falta `PLAN.md`, pará y pedí que primero se use `@plan-revision`.
2. Elegí el paso: el que pidió el usuario o, si no dijo, el primero sin marcar `[ ]` en `PLAN.md`.
3. Si ya existe `specs/spec-NN.md` para ese paso, mostrala y no la reescribas, salvo que te lo pidan.
4. **Leé el código real de los archivos de ese paso, entero**, antes de escribir la spec.
   Citá líneas concretas: una propuesta sin `archivo:línea` no sirve.
5. Escribí `specs/spec-NN.md` (NN con dos cifras: 01, 02…) con esta plantilla, en español simple y frases cortas:

```markdown
# spec-NN · <título del paso>

**Estado:** PENDIENTE
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** N · **Archivos que toca:** `...` · **Requisitos de SPEC.md:** R...

## Qué hace hoy este código
2 a 4 líneas: qué hace el archivo tal como está, sin juzgarlo.

## Hallazgos
| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🔴 Rompe | `archivo:12` | ... | ... |

## Cambios propuestos
Para cada hallazgo, el cambio **más chico** que lo resuelve, con antes/después:

```diff
- línea como está
+ línea como quedaría
```

**Por qué:** una línea. **Para qué:** una línea.

## Lo que NO se toca en este paso
Lo que queda igual a propósito (y, si corresponde, de qué paso es).

## Criterios de aceptación
- [ ] Un criterio por línea, comprobable (qué tiene que pasar, no cómo programarlo).
- [ ] La verificación del paso: `<comando de PLAN.md>` → <lo que tiene que mostrar>.
- [ ] El código sigue teniendo los **mismos nombres** de la tabla de `PLAN.md`.
- [ ] Cada bloque tocado tiene su comentario en español simple (`AGENTS.md`).
- [ ] No se agregaron dependencias, clases ni archivos que la spec no pida.

## Commit sugerido
(lo completa `@spec-aplicar` al terminar)
```

6. Separá siempre lo **obligatorio** (🔴, rompe la consigna) de lo **opcional** (🟡 🔵 ⚪),
   así puedo aprobar una parte y rechazar otra.
7. Si un cambio implica renombrar, mover o borrar algo mío, va en su propia fila, con el motivo bien claro.
8. Al terminar, mostrá un resumen de 3 líneas y decí:
   **"Revisá la spec. Si estás de acuerdo, cambiá `Estado: PENDIENTE` por `Estado: APROBADO` y corré `@spec-aplicar NN`."**
   Pará ahí: no toques código.
