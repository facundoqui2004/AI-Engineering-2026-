# Kit OpenCode · Pre-entrega 2

Todo lo necesario para construir la pre-entrega 2 con **OpenCode**, en vivo.

## Qué hay acá

| Archivo | Para qué sirve |
|---|---|
| `AGENTS.md` | Las **reglas** del proyecto: código simple, comentado en español, con los nombres del plan |
| `SPEC.md` | **Qué** tiene que hacer el programa |
| `PLAN.md` | **En qué orden** se construye: 8 pasos, cada uno con su verificación |
| `.opencode/skills/` | Las skills `@spec`, `@plan`, `@spec-paso`, `@spec-implement` y `@testear` |

> `.opencode` empieza con punto: si no lo ves en el explorador, activá "Elementos ocultos".

## Cómo usarlo

1. Copiá la carpeta de la **pre-entrega 1** como `pre-entrega-2`.
2. Pegá **todo el contenido de esta carpeta** (incluido `.opencode/`) dentro de `pre-entrega-2`. No hace falta copiar este `LEEME.md`.
3. Abrí la terminal en `pre-entrega-2` y corré `opencode`.
4. Para cada paso del plan, el mismo ciclo:

```
@spec-paso 1          → escribe specs/spec-01.md (Estado: PENDIENTE)
                        vos la revisás y cambiás a  Estado: APROBADO
@spec-implement 1     → implementa, verifica, la deja IMPLEMENTADO y te sugiere el commit
git add ... / git commit -m "..."   → el commit lo hacés vos, con el mensaje sugerido
@spec-paso 2
...
@testear
```

Si corrés `@spec-implement` con la spec sin aprobar, el agente no hace nada: es a propósito.

**Modo Plan y modo Build:** en OpenCode, la tecla **Tab** cambia entre *Plan* (solo conversa, no toca archivos) y *Build* (escribe y corre comandos). Las skills que escriben archivos van en **Build**.

## Si querés mostrar el flujo completo desde cero

Borrá `SPEC.md` y `PLAN.md` antes del paso 2 de arriba, y empezá con:

```
@spec Quiero un extractor que reciba un texto técnico y devuelva tecnologías, criticidad y resumen, validado con Pydantic
@plan
```

Ojo: así la spec y el plan pueden salir distintos a los de la solución. Para la clase conviene usar los de este kit.
