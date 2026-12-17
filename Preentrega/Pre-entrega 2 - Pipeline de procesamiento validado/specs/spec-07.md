# spec-07 · El ejemplo (`main.py`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 7 · **Archivos que toca:** `main.py` · **Requisitos de SPEC.md:** R6, R7, R9

## Qué hace hoy este código

`main.py` importa `crear_cadena_prompt()`, arma la cadena, la invoca con
`await cadena.ainvoke({"texto": "Inteligencia Artificial"})` y muestra cada campo con `print` uno por uno.
No usa `process_text`, no configura logs, no maneja errores ni imprime JSON; tampoco tiene comentarios.

## Comprobación hecha (no supuesta)

Con `LLM_PROVIDER=mock` y `logging.basicConfig(level=logging.INFO)`:

```
INFO: Análisis completado con éxito: Redis no responde porque se llenó la memoria del servidor.
resultado.model_dump_json(indent=2) ->
{
  "tecnologias": ["Redis"],
  "nivel_de_criticidad": "alto",
  "resumen": "Redis no responde porque se llenó la memoria del servidor.",
  "puntos_clave": ["La memoria está llena", "El servicio quedó caído"],
  "ejemplo_practico": "Revisar maxmemory en redis.conf y borrar claves viejas."
}
```

Sin `logging.basicConfig(level=logging.INFO)`, el log INFO de éxito no se ve en consola (el de error sí sale
por stderr). `process_text` ya está disponible en `src/chains/pipeline.py` desde la spec-06.

## Hallazgos

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🔴 Rompe | `main.py:4-5` | Llama a `crear_cadena_prompt()` y a `cadena.ainvoke(...)` directo, sin usar `process_text`; no configura logs | Si la key es inválida o no hay internet, la excepción sale del `main` y el script se cae con traceback; además el log INFO de éxito no se muestra en consola (R7) |
| 2 | 🔴 Rompe | `main.py:7-15` | Imprime campo por campo con `print`, no JSON, y accede a `resultado.*` sin comprobar si es `None` | La verificación del paso 7 pide un JSON legible con todos los campos; si `process_text` devuelve `None`, el acceso a los campos tira `AttributeError` (R7) |
| 3 | 🟡 Mejora | `main.py:5` | El texto de ejemplo es `"Inteligencia Artificial"` | El PLAN pide analizar un log de ejemplo y el prompt pide un texto técnico; un log realista muestra mejor el flujo |
| 4 | 🟡 Mejora | `main.py:1-3` | Falta la línea en blanco entre los imports y la función; el archivo no termina en salto de línea | PEP 8 y prolijidad (`INFORME.md` 26 y 29) |
| 5 | 🔵 Comentario | `main.py:1-20` | Sin docstring de archivo ni de `main()`; sin comentarios de bloques ni paralelo con JavaScript | R9/`AGENTS.md`: el ejemplo también tiene que entenderse leyendo solo los comentarios |
| 6 | ⚪ Opcional | `main.py:10` | `print(f"\nPuntos Clave:")` es una f-string sin huecos | Desaparece solo al reemplazar la salida por JSON (hallazgo 2) |

## Cambios propuestos

**Obligatorio (hallazgos 1 y 2):** usar `process_text`, configurar `logging.basicConfig(level=logging.INFO)`,
cortar si el resultado es `None` e imprimir `model_dump_json(indent=2)`.
**Mejoras (hallazgos 3, 4 y 5):** log de ejemplo, docstring/comentarios y formato. El hallazgo 6 se resuelve
solo con el cambio del JSON.

```diff
+"""Ejemplo de uso: analiza un log de ejemplo y muestra el JSON del resultado.
+
+Es la punta del flujo: texto → prompt → modelo → RespuestaTecnica.
+Se corre con `python main.py`.
+"""
+
 import asyncio
-from src.chains.pipeline import crear_cadena_prompt
+import logging
+
+from src.chains.pipeline import process_text
+
+
 async def main() -> None:
-    cadena = crear_cadena_prompt()
-    resultado = await cadena.ainvoke({"texto": "Inteligencia Artificial"})
-
-    print(f"Resultado del prompt: {resultado.tecnologias}")
-    print(f"Dificultad: {resultado.nivel_de_criticidad}")
-    print(f"\nResumen:\n{resultado.resumen}")
-    print(f"\nPuntos Clave:")
-
-    for punto in resultado.puntos_clave:
-        print(f"- {punto}")
-
-    print(f"\nEjemplo prácticos:\n{resultado.ejemplo_practico}")
-
-
-
+    """Analiza un log de ejemplo y muestra el resultado como JSON legible."""
+    # 1) LOGS: muestra en consola los logs de éxito y error (como console.log en JS).
+    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
+
+    # 2) ANÁLISIS: process_text atrapa los errores, loguea y devuelve None si algo falla.
+    log_de_ejemplo = (
+        "ERROR 2026-12-17 14:02:11 redis[1842]: "
+        "OOM command not allowed when used memory > 'maxmemory'. Redis dejó de responder."
+    )
+    resultado = await process_text(log_de_ejemplo)
+
+    # Si no se pudo analizar, ya quedó el log de error; se sale sin acceder a campos de None.
+    if resultado is None:
+        return
+
+    # 3) SALIDA: model_dump_json convierte el formulario a JSON con sangría legible.
+    print(resultado.model_dump_json(indent=2))
+
+
 if __name__ == "__main__":
+    # asyncio.run ejecuta la función async (como esperar una promesa en JS).
     asyncio.run(main())
```

**Por qué:** `main.py` no usaba `process_text` (se caía con errores), no mostraba el log de éxito, no chequeaba
`None` y no imprimía JSON; además le faltaban los comentarios de R9.
**Para qué:** que `python main.py` muestre el log de éxito y el análisis completo como JSON legible, y que ante
un error loguee y termine limpio sin traceback.

## Lo que NO se toca en este paso

- **No se toca** `src/chains/pipeline.py` (`process_text`, `.with_retry()`, logs y `None` ya quedaron en la
  spec-06), ni `src/config.py`, `src/schemas/models.py`, `src/prompts/templates.py` ni `src/client/llm.py`.
- **No se toca** `README.md` (el ejemplo JSON del README es el paso 9), ni `tests/`/`pytest.ini` (paso 8),
  ni `.env`, ni `.venv/`.
- **No se cambia** el nombre ni la firma `async def main() -> None`, ni el bloque
  `if __name__ == "__main__": asyncio.run(main())`.
- **No se agrega** un `try/except` propio en `main`: `process_text` ya atrapa los errores; acá solo se revisa si
  devolvió `None`.
- **No se agregan** librerías externas ni argumentos por línea de comandos: `model_dump_json(indent=2)` ya viene
  con Pydantic y el `logging` es de la biblioteca estándar.

## Criterios de aceptación

- [x] `main.py` importa y usa `process_text`; ya no importa ni llama a `crear_cadena_prompt` directo.
- [x] `main()` llama a `logging.basicConfig(level=logging.INFO, ...)` antes de `process_text`, y el log INFO de éxito se muestra en consola.
- [x] Si `process_text` devuelve `None` (simulado en la verificación), `main()` termina sin excepción y no accede a campos de `None`.
- [x] La salida del caso exitoso es un JSON legible con los 5 campos: `tecnologias`, `nivel_de_criticidad`, `resumen`, `puntos_clave` y `ejemplo_practico`.
- [x] El texto que se analiza es un log de ejemplo (ya no dice `"Inteligencia Artificial"`).
- [x] La verificación del paso: `$env:LLM_PROVIDER="mock"; python main.py` → muestra un log INFO de éxito y un JSON con todos los campos (se usa `mock` para no gastar tokens).
- [x] `main()` conserva su nombre y firma, y el archivo se sigue pudiendo correr con `if __name__ == "__main__": asyncio.run(main())`.
- [x] `main.py` tiene docstring de archivo, docstring de una línea en `main()` y comentarios de bloques numerados (`# 1) LOGS`, `# 2) ANÁLISIS`, `# 3) SALIDA`) con los paralelos de JavaScript (`console.log`, `async`/`await`).
- [x] No se agregaron dependencias, clases ni archivos que la spec no pida (solo `logging` de la stdlib y `process_text` que ya existe).

## Commit sugerido

```bash
git add main.py specs/spec-07.md PLAN.md INFORME.md
git commit -m "Preentrega 2 : Versión 1 | Post: main llamaba a la cadena directo y sin JSON | Now: process_text, logs visibles, guarda de None, log de ejemplo, JSON legible y comentarios (spec-07)"
```

**Descripción:** `main.py` ahora usa `process_text`, activa `logging.basicConfig(level=logging.INFO)` para ver el
log de éxito, sale limpio si el resultado es `None` e imprime `model_dump_json(indent=2)` con un log de ejemplo.
Se agregaron docstring de archivo y de `main()` y comentarios de bloques numerados con paralelos de JavaScript.
