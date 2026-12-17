---
name: testear
description: Escribe y corre tests con pytest contra el código que ya existe, a partir de la sección "Casos de prueba" de SPEC.md, usando modelos falsos. Usar después de revisar la cadena.
---

# Testear el código escrito a mano

Los tests se escriben **contra el código que existe**, con sus nombres reales.
Si un test no pasa, **no cambies el código por tu cuenta**: primero decidí dónde está el error.

1. Leé la sección **Casos de prueba** de `SPEC.md`, la tabla de nombres de `PLAN.md` y las reglas de `AGENTS.md`.
   Si existe la spec del paso de tests (`specs/spec-NN.md`) y está `APROBADO`, usá también sus criterios.
2. **Leé el código a testear antes de escribir el primer test**: los nombres de funciones, qué reciben y qué
   devuelven salen del código, no de lo que te parece. Si una función no es testeable como está
   (por ejemplo, no se le puede pasar un modelo falso), **no la cambies**: anotalo como hallazgo y pedí
   `@spec-hallazgo` para ese cambio.
3. Escribí **un test por caso** en `tests/`, con `pytest`. Es para alumnos, así que:
   - El nombre del test dice qué verifica (ej.: `test_reintenta_si_el_formulario_viene_mal`).
   - Un docstring de una línea explicando el caso en español simple.
   - Comentarios cortos para las partes que no se entienden solas (ej.: qué simula el modelo falso).
   - **Nunca llames a un modelo real**: usá un modelo falso (`RunnableLambda` o `FakeListChatModel`).
     Los tests no gastan tokens.
   - Para código async, usá `asyncio.run(...)` dentro del test.
4. Corré `python -m pytest -v`.
5. Si un test falla, explicá en una oración si el error está en el **test** o en el **código**:
   - en el **test** → arreglalo vos;
   - en el **código** → **no lo toques**: mostrá el hallazgo (archivo:línea, qué pasa, qué proponés)
     y pedí `@spec-hallazgo` para ese arreglo.
6. Al terminar, mostrá una tabla: caso de `SPEC.md` → test → ✅ / ❌, y una fila por requisito `RN` que
   quedó cubierto. Si existe el paso de tests en `PLAN.md`, marcalo con `[x]`.
7. Sugerí el commit, sin hacerlo: `git add tests/ pytest.ini` y
   `git commit -m "test: casos de prueba del pipeline"`, con 2 líneas de descripción.
