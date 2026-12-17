---
name: spec
description: Escribe o actualiza SPEC.md como contrato de revisión del código que ya existe (qué tiene que cumplir, no cómo programarlo). Usar después de @auditar y antes de @plan-revision.
---

# Escribir la spec de revisión

Tu trabajo es escribir `SPEC.md`. **No escribas código.**
Ojo: acá la spec **no inventa un programa nuevo**, describe **qué tiene que cumplir el código que ya está escrito**.
La van a leer alumnos que están aprendiendo: tiene que ser simple y clara.

1. Leé `AGENTS.md`, el código que existe y, si está, `INFORME.md`. Si no hay código todavía, pará y pedí `@auditar`.
2. Si falta algo importante (qué entra, qué sale, qué pasa si falla), hacé **como máximo 3 preguntas** cortas.
3. Escribí `SPEC.md` en español simple, con estas secciones:
   1. **Objetivo**: qué tiene que lograr el código y qué significa "está bien", en 1 o 2 oraciones.
   2. **Entrada de la revisión**: la lista real de archivos que se revisan.
   3. **Qué tiene que cumplir el código (contrato)**: una tabla `# | Requisito | Cómo se comprueba`,
      numerada `R1`, `R2`… Cada requisito tiene que ser **comprobable** (un comando, un test, un `grep`).
   4. **Cómo funciona**: el flujo esperado en una línea (ej.: `texto → prompt → modelo → resultado`).
   5. **Qué pasa si algo falla**: tabla situación → qué tiene que hacer el programa.
   6. **Qué se revisa en cada archivo**: tabla archivo → qué se espera encontrar ahí.
   7. **Casos de prueba**: lista numerada, cada caso verificable con un modelo falso.
   8. **Fuera de alcance de la revisión**: qué NO se toca (arquitectura, nombres, `.env`, `.venv`).
4. Los requisitos salen de **la consigna**, no de lo que el código hace hoy.
   Si el código ya cumple uno, igual va en la tabla: la spec es el contrato, no la lista de errores.
5. Frases cortas. Nada de jerga sin explicar.
6. Al terminar, mostrá un resumen de 3 líneas y preguntá si hay que cambiar algo.
   El siguiente paso es `@plan-revision`.
