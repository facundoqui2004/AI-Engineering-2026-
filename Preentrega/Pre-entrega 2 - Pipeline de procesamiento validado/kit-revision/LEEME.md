# Kit OpenCode · Pre-entrega 2 · **Modo revisión**

Todo lo necesario para que OpenCode **revise y mejore** el código que escribí a mano,
en vez de escribirlo él. Mismo flujo que el kit original, pero el agente nunca arranca de cero.

## Qué hay acá

| Archivo | Para qué sirve |
|---|---|
| `AGENTS.md` | Las **reglas**: el agente propone, yo apruebo; cambio mínimo; comentarios obligatorios |
| `SPEC.md` | **Qué tiene que cumplir** el código ya escrito (contrato R1-R10 + casos de prueba) |
| `PLAN.md` | **En qué orden** se revisa: 10 pasos, cada uno con su verificación |
| `.opencode/skills/` | Las skills `@auditar`, `@spec`, `@plan-revision`, `@spec-hallazgo`, `@spec-aplicar` y `@testear` |
| `INFORME.md` | Lo escribe `@auditar`: los hallazgos del código tal como está hoy |

> `.opencode` empieza con punto: si no lo ves en el explorador, activá "Elementos ocultos".

## Diferencia con el kit original

| Kit original (crear) | Este kit (revisar) |
|---|---|
| `@spec` inventa qué hacer | `@spec` escribe el contra qué se revisa lo que ya existe |
| `@plan` planifica archivos nuevos | `@plan-revision` planifica el orden de revisión de archivos existentes |
| `@spec-paso N` describe qué programar | `@spec-hallazgo N` describe qué se encontró y qué se propone mejorar |
| `@spec-implement N` escribe el código | `@spec-aplicar N` aplica el cambio **mínimo** aprobado sobre mi código |
| — | `@auditar` lee todo y escribe `INFORME.md` sin tocar nada |

## Cómo usarlo

1. Copiá **todo el contenido de esta carpeta** (incluido `.opencode/`) dentro de la carpeta del proyecto,
   al lado de `main.py` y `src/`. No hace falta copiar este `LEEME.md`.
2. Abrí la terminal ahí y corré `opencode`.
3. Primero la auditoría, una sola vez:

```
@auditar              → lee el código y escribe INFORME.md (no toca nada)
```

4. Después, para cada paso del plan, el mismo ciclo:

```
@spec-hallazgo 1      → escribe specs/spec-01.md (Estado: PENDIENTE)
                        yo la reviso y cambio a  Estado: APROBADO
@spec-aplicar 1       → aplica solo esa mejora, verifica, la deja IMPLEMENTADO y sugiere el commit
git add ... / git commit -m "..."   → el commit lo hago yo, con el mensaje sugerido
@spec-hallazgo 2
...
@testear
```

Si corrés `@spec-aplicar` con la spec sin aprobar, el agente no hace nada: es a propósito.

**Modo Plan y modo Build:** en OpenCode, la tecla **Tab** cambia entre *Plan* (solo conversa, no toca archivos)
y *Build* (escribe y corre comandos).
`@auditar`, `@spec-hallazgo` y `@spec` van bien en **Plan**; `@spec-aplicar` y `@testear` necesitan **Build**.

## Si `SPEC.md` o `PLAN.md` no coinciden con tu código

Los de este kit están escritos contra el repo tal como estaba al armarlo.
Si moviste archivos o cambiaste nombres, regeneralos:

```
@spec              → reescribe SPEC.md leyendo el código actual
@plan-revision     → reescribe PLAN.md con el orden de revisión
```
