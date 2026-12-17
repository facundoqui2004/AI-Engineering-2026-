# spec-11 · Estructura final: dejar la carpeta como dice `PLAN.md`

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** cierre (después del paso 10) · **Archivos que toca:** `kit-revision/`, `LEEME.md`, 5 carpetas de `.opencode/skills/` · **Requisitos de SPEC.md:** ninguno de código

## Qué hace hoy este código

El código ya respeta el árbol de "Cómo queda la carpeta al final" (`PLAN.md`): `main.py`, `src/` con
`config.py`, `schemas/`, `prompts/`, `client/` y `chains/`, `tests/`, `pytest.ini`, `requeriments.txt`,
`README.md`, `INFORME.md`, `specs/`, `SPEC.md`, `PLAN.md`, `AGENTS.md` y `.opencode/`. No hay que mover ni
renombrar **ningún archivo de código**.

Lo que sobra son restos del kit, que no aparecen en ese árbol.

## Comprobación hecha (no supuesta)

```
diff -rq kit-revision/.opencode .opencode
  -> las 6 skills de kit-revision/ son idénticas a las de la raíz
  -> la raíz tiene 5 de más: plan, spec-implement, spec-imprement, spec-paso, spect
diff -q kit-revision/AGENTS.md AGENTS.md   -> idénticos
wc -c .opencode/skills/spect/SKILL.md .opencode/skills/spec-imprement/SKILL.md   -> 0 bytes (vacíos)
LEEME.md:31  -> "No hace falta copiar este LEEME.md" (es el instructivo del kit, no del proyecto)
```

## Hallazgos

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🟡 Mejora | `kit-revision/` | Es una copia completa del kit (AGENTS, SPEC, PLAN, INFORME, LEEME y skills), ya anotada en `INFORME.md` (hallazgo 42) | No está en el árbol de `PLAN.md`; son dos copias del mismo contrato que se van a desincronizar |
| 2 | 🟡 Mejora | `LEEME.md` | Es el instructivo del kit; él mismo dice que no hace falta copiarlo (`LEEME.md:31`) | No está en el árbol de `PLAN.md` y puede confundirse con `README.md` |
| 3 | 🟡 Mejora | `.opencode/skills/plan/`, `spec-paso/`, `spec-implement/` | Skills del kit viejo ("modo creación"), reemplazadas por `plan-revision`, `spec-hallazgo` y `spec-aplicar` | OpenCode las sigue ofreciendo; un `@spec-implement` escribe código desde cero, contra la regla de oro de `AGENTS.md` |
| 4 | ⚪ Opcional | `.opencode/skills/spect/`, `spec-imprement/` | Carpetas con `SKILL.md` **vacío** y nombre mal escrito (`spec`, `spec-implement`) | No hacen nada, pero ensucian la lista de skills |

## Cambios propuestos

Ninguno es obligatorio: no rompen la consigna. Se hacen porque **el autor pidió que la estructura quede igual que
en `PLAN.md`**. Se borran con `git rm` para que quede registrado y se pueda volver atrás con `git restore`.

```diff
- kit-revision/                      (carpeta entera)
- LEEME.md
- .opencode/skills/plan/
- .opencode/skills/spec-paso/
- .opencode/skills/spec-implement/
- .opencode/skills/spect/            (vacía)
- .opencode/skills/spec-imprement/   (vacía)
```

**Por qué:** ninguno de esos archivos aparece en "Cómo queda la carpeta al final".
**Para qué:** que el repo tenga una sola copia del contrato y que OpenCode solo ofrezca las skills del modo revisión.

## Lo que NO se toca en este paso

- **Ningún archivo de código** (`main.py`, `src/`, `tests/`, `pytest.ini`): ya están donde dice el plan.
- **No se renombra nada**, tampoco `requeriments.txt` (`PLAN.md` usa ese nombre).
- **No se tocan** `.env`, `.venv/`, `.vscode/` (locales) ni los `__init__.py` de `src/` (hacen falta para los imports).
- Las 6 skills del modo revisión (`auditar`, `spec`, `plan-revision`, `spec-hallazgo`, `spec-aplicar`, `testear`) quedan.

## Criterios de aceptación

- [x] No existen `kit-revision/` ni `LEEME.md`.
- [x] `.opencode/skills/` tiene solo `auditar`, `spec`, `plan-revision`, `spec-hallazgo`, `spec-aplicar` y `testear`.
- [x] `python -m pytest -v` sigue pasando igual que antes (no se tocó código).
- [x] La carpeta coincide con el árbol de `PLAN.md` (salvo `.env`, `.venv/`, `.vscode/` y los `__init__.py`).

## Commit sugerido

```bash
git add -A kit-revision LEEME.md .opencode/skills specs/spec-11.md INFORME.md
git commit -m "Preentrega 2 : Versión 1 | [Post: restos del kit (kit-revision/, LEEME.md, skills viejas) | Now: carpeta igual al árbol de PLAN.md] (spec-11)"
```

**Descripción:** se borraron `kit-revision/`, `LEEME.md` y las skills viejas o vacías (`plan`, `spec-paso`,
`spec-implement`, `spect`, `spec-imprement`) para que la carpeta coincida con el árbol de `PLAN.md` y queden
solo las 6 skills del modo revisión. No se tocó código; los 5 tests siguen pasando. `PLAN.md` no tiene paso 11,
así que no se modificó.
