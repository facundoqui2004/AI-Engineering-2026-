---
name: spec-aplicar
description: Aplica sobre el código escrito a mano las mejoras de una spec numerada APROBADA (specs/spec-NN.md) - solo ese paso, con el cambio mínimo y comentado, verifica sus criterios y sugiere el commit. Si la spec no está APROBADO, no hace nada. Usar como "@spec-aplicar 01".
---

# Aplicar una spec de revisión aprobada

1. Leé `specs/spec-NN.md`, `SPEC.md`, `PLAN.md` y `AGENTS.md` completos.
   Si la spec no existe, pará y pedí `@spec-hallazgo NN`.
2. **Mirá el `Estado` de la spec:**
   - Si **no** dice `APROBADO`, pará y respondé solo:
     *"La spec-NN está en estado <estado>. Revisala y cambiá el Estado a APROBADO para que la aplique."*
     No toques ningún archivo.
   - Si dice `APROBADO`, seguí.
3. Leé **el archivo entero** antes de cambiar una línea. Nunca edites a ciegas ni reescribas de memoria.
4. Antes de escribir, contá en 2 líneas qué vas a cambiar y en qué archivos.
5. Aplicá **solo** los cambios aprobados de esta spec, con el **cambio más chico** que los cumpla:
   - Usá **exactamente** los nombres que ya existen (tabla "Nombres que ya existen" de `PLAN.md`).
   - **No reescribas el archivo entero** si alcanza con tocar unas líneas.
   - Nada de lo que está en "Lo que NO se toca en este paso".
   - Sin clases, patrones ni dependencias que la spec no pida. Funciones cortas, nombres claros en español.
   - Comentarios según "Cómo comentar" de `AGENTS.md`: docstring arriba del archivo, uno de una línea en
     cada función y un comentario corto arriba de cada bloque.
   - Las keys siempre desde `config.py` / `.env`. Nunca toques `.env` ni `.venv/`.
6. Mostrá el resultado como **antes / después** (solo las líneas que cambiaron) y, debajo de cada uno,
   una línea con el porqué. Si un cambio salió distinto a lo aprobado, decilo y explicá por qué.
7. Releé el archivo: ¿se entiende leyendo solo los comentarios? Si no, completalos.
8. Comprobá **cada criterio de aceptación** (corré la verificación y mostrá lo que salió) y marcalo `[x]`
   en la spec. Si uno falla, explicá en una oración qué pasó, arreglalo y volvé a comprobar.
   Si para que pase haría falta un cambio que **no** está aprobado, **pará y preguntá**: no lo hagas.
9. Cuando todos están `[x]`: cambiá la spec a `Estado: IMPLEMENTADO` y marcá el paso con `[x]` en `PLAN.md`.
   Si existe `INFORME.md`, marcá ahí los hallazgos que quedaron resueltos.
10. **Commit sugerido. No hagas `git commit` ni `git push`**: el commit lo hago yo.
    Completá la sección "Commit sugerido" de la spec y mostrala así:

    ```bash
    git add <los archivos que cambiaste, incluida la spec y PLAN.md>
    git commit -m "<tipo>: <qué se revisó o mejoró, corto y en español> (spec-NN)"
    ```

    - `<tipo>`: `fix` (arreglo de algo que rompía), `refactor` (misma función, más simple o más claro),
      `docs` (comentarios o README), `chore` (entorno o dependencias) o `test` (tests).
    - Debajo, una **descripción** de 2 o 3 líneas: qué cambió y por qué (sirve para el cuerpo del commit o la PR).
11. Terminá con un resumen de 3 líneas: qué se arregló, qué quedó pendiente y cuál es el próximo paso.
    **Pará ahí.** El siguiente paso es `@spec-hallazgo siguiente`.
