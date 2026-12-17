# spec-08 · Los tests (`tests/`, `pytest.ini`)

**Estado:** APROBADO
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 8 · **Archivos que toca:** `tests/__init__.py`, `tests/test_pipeline.py`, `pytest.ini` · **Requisitos de SPEC.md:** R1, R3, R4, R5, R6, R7, R9

## Qué hace hoy este código

No existe la carpeta `tests/` ni el archivo `pytest.ini`, así que los 5 casos de prueba de `SPEC.md` §7 no
están cubiertos y `python -m pytest -v` no encuentra ningún test. `requeriments.txt:6` ya incluye `pytest` y
`.gitignore:4` ya ignora `.pytest_cache/`, pero `pytest` todavía **no está instalado en `.venv`**.

## Comprobación hecha (no supuesta)

Con `settings.llm_provider = "mock"` para el caso 1 y `ModeloFalsoPrueba` (un `RunnableLambda` falso) para los
demás, se simularon los 5 casos en Python sin crear archivos:

```
[OK] caso 1: ['Redis']
[OK] caso 2: RespuestaTecnica llamadas: 2
[OK] caso 3: None llamadas: 3 | log: Error al analizar el texto: 1 validation error for RespuestaTecnica ...
[OK] caso 4: criticidad inválida -> ValidationError
[OK] caso 5: tecnologías vacías -> ValidationError
```

- El caso 2 usa el `crear_cadena_prompt(modelo)` y el `process_text(texto, cadena)` que ya dejó la spec-06.
- El caso 3 tarda unos segundos porque `.with_retry()` espera entre intento e intento; es lo esperado.
- Ningún caso llama a un modelo real ni gasta tokens.
- **Prerrequisito para `@spec-aplicar 08`:** como la regla es no tocar `.venv/`, antes de aplicar hay que
  instalar `pytest` desde `requeriments.txt`:
  `.\.venv\Scripts\python.exe -m pip install -r requeriments.txt`.

## Hallazgos

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🔴 Rompe | `tests/` (no existe) | No hay carpeta `tests/` ni archivo de tests | Los 5 casos de `SPEC.md` §7 no están cubiertos y `python -m pytest -v` no corre nada |
| 2 | 🔴 Rompe | `pytest.ini` (no existe) | Falta `pytest.ini` con `pythonpath = .` | `PLAN.md:43` lo pide para que los tests puedan hacer `from src...` sin depender de cómo se invoque pytest |
| 3 | 🟡 Mejora | `.venv` | `pytest` está en `requeriments.txt:6` pero no instalado en `.venv` | No se puede correr la verificación hasta instalarlo; el agente no toca `.venv/` |
| 4 | 🔵 Comentario | tests nuevos | Los tests tienen que tener nombre en español, docstring de una línea y comentarios cortos | `testear` y `AGENTS.md`: se leen solos y explican qué simula cada modelo falso |
| 5 | ⚪ Opcional | `tests/` | Se podrían agregar tests extra de R2 (prompt) o de R7 con key inválida | No están en los 5 casos de `SPEC.md` §7; se pueden sumar más adelante si sobran ganas |

## Cambios propuestos

**Obligatorio (hallazgos 1 y 2):** crear `tests/__init__.py` (vacío, como pide `PLAN.md:41`),
`tests/test_pipeline.py` con un test por cada caso de `SPEC.md` §7 y `pytest.ini`.
**Mejora (hallazgo 3):** instalar `pytest` en `.venv` antes de aplicar (lo corre el autor; no es cambio de
código). **Comentarios (hallazgo 4):** cada test lleva su docstring y comentarios cortos.

```diff
+ # tests/__init__.py (archivo vacío, solo marca que tests/ es un paquete)
```

```diff
+"""Tests del pipeline: cadena LCEL, reintentos, async y validación.
+
+Se corren con `python -m pytest -v` y usan solo modelos falsos (nunca gastan tokens).
+"""
+
+import asyncio
+# logging: para capturar el log de error con caplog.
+import logging
+
+# RunnableLambda: convierte una función en un runnable para simular el modelo.
+from langchain_core.runnables import RunnableLambda
+import pytest
+# ValidationError: error que tira Pydantic cuando un dato no cumple la regla.
+from pydantic import ValidationError
+from src.chains.pipeline import crear_cadena_prompt, process_text
+from src.config import settings
+from src.schemas.models import RespuestaTecnica
+
+# Respuesta válida de ejemplo para armar los datos de prueba.
+RESPUESTA_VALIDA = {
+    "tecnologias": ["Redis"],
+    "nivel_de_criticidad": "alto",
+    "resumen": "Redis no responde porque se llenó la memoria del servidor.",
+    "puntos_clave": ["La memoria está llena", "El servicio quedó caído"],
+    "ejemplo_practico": "Revisar maxmemory en redis.conf y borrar claves viejas.",
+}
+
+
+# 1) MODELO FALSO PARA PRUEBAS: simula respuestas buenas o malas, sin internet.
+class ModeloFalsoPrueba:
+    """Modelo de mentira: repite el comportamiento indicado en cada llamada."""
+
+    def __init__(self, respuestas: list[str]):
+        self.respuestas = respuestas  # "mal" o "bien" por llamada
+        self.llamadas = 0  # cuenta cuántas veces se llamó al modelo
+
+    def with_structured_output(self, schema, **kwargs):
+        """Devuelve un runnable que arma el formulario (bien o mal) según la llamada."""
+        def generar(_entrada):
+            self.llamadas += 1
+            # Si se acabaron las respuestas, repite la última (así "mal" falla siempre).
+            comportamiento = self.respuestas[min(self.llamadas - 1, len(self.respuestas) - 1)]
+            if comportamiento == "mal":
+                # Criticidad inválida: Pydantic tira ValidationError, igual que con el modelo real.
+                return schema(**{**RESPUESTA_VALIDA, "nivel_de_criticidad": "critico"})
+            return schema(**RESPUESTA_VALIDA)
+
+        return RunnableLambda(generar)
+
+
+# 2) CASOS DE PRUEBA de SPEC.md §7 (uno por caso).
+def test_modelo_falso_devuelve_analisis_valido(monkeypatch):
+    """Caso 1: con el modo mock devuelve un análisis válido con al menos una tecnología."""
+    # Forzamos el proveedor falso para no pedir keys ni llamar a internet.
+    monkeypatch.setattr(settings, "llm_provider", "mock")
+
+    resultado = asyncio.run(process_text("Redis no responde"))
+
+    assert isinstance(resultado, RespuestaTecnica)
+    assert len(resultado.tecnologias) >= 1
+
+
+def test_reintenta_si_el_formulario_viene_mal():
+    """Caso 2: si el modelo falla la 1ª vez y acierta la 2ª, reintenta y devuelve el resultado."""
+    modelo = ModeloFalsoPrueba(["mal", "bien"])
+    cadena = crear_cadena_prompt(modelo)
+
+    resultado = asyncio.run(process_text("Redis no responde", cadena))
+
+    assert isinstance(resultado, RespuestaTecnica)
+    assert modelo.llamadas == 2
+
+
+def test_siempre_mal_devuelve_none(caplog):
+    """Caso 3: si el modelo responde siempre mal, devuelve None sin romper el programa."""
+    modelo = ModeloFalsoPrueba(["mal"])
+    cadena = crear_cadena_prompt(modelo)
+
+    # caplog guarda los logs para poder revisar el de error.
+    with caplog.at_level(logging.ERROR, logger="src.chains.pipeline"):
+        resultado = asyncio.run(process_text("Redis no responde", cadena))
+
+    assert resultado is None
+    assert modelo.llamadas == 3  # probó los 3 intentos de .with_retry()
+    assert "Error al analizar el texto" in caplog.text
+
+
+def test_criticidad_invalida_da_validation_error():
+    """Caso 4: un valor fuera de los permitidos en criticidad da ValidationError."""
+    datos = {**RESPUESTA_VALIDA, "nivel_de_criticidad": "critico"}
+
+    with pytest.raises(ValidationError):
+        RespuestaTecnica(**datos)
+
+
+def test_tecnologias_vacias_da_validation_error():
+    """Caso 5: una lista de tecnologías vacía da ValidationError."""
+    datos = {**RESPUESTA_VALIDA, "tecnologias": []}
+
+    with pytest.raises(ValidationError):
+        RespuestaTecnica(**datos)
```

```diff
+[pytest]
+# Agrega la raíz del proyecto al path para importar `src` (como NODE_PATH en JS).
+pythonpath = .
```

**Por qué:** no existían los tests ni la configuración de pytest, y `pytest` no estaba instalado en `.venv`.
**Para qué:** cubrir los 5 casos de `SPEC.md` §7 con modelos falsos, sin gastar tokens, y poder correrlos con
`python -m pytest -v`.

## Lo que NO se toca en este paso

- **No se toca** `src/` (`config.py`, `schemas/models.py`, `prompts/templates.py`, `client/llm.py`,
  `chains/pipeline.py`) ni `main.py`: los tests se escriben contra el código que ya existe.
- **No se toca** `README.md` (paso 9), ni `.env`, ni `.venv/` (salvo que el autor instale `pytest`), ni
  `requeriments.txt` (`pytest` ya está en la línea 6), ni `.gitignore` (`.pytest_cache/` ya está).
- **No se agregan** dependencias nuevas como `pytest-asyncio` ni plugins: los tests async usan `asyncio.run()`
  como pide `testear`.
- **No se cambian** los nombres reales del código: `RespuestaTecnica`, `settings`, `crear_cadena_prompt` y
  `process_text`; el único nombre nuevo es el ayudante de test `ModeloFalsoPrueba`.

## Criterios de aceptación

- [ ] Existen `tests/__init__.py` (vacío), `tests/test_pipeline.py` y `pytest.ini` con `pythonpath = .`.
- [ ] Hay un test por cada uno de los 5 casos de `SPEC.md` §7, con nombre descriptivo en español, docstring de una línea y comentarios cortos.
- [ ] Ningún test llama a un modelo real ni gasta tokens: usan `settings.llm_provider = "mock"`, `ModeloFalsoPrueba` o `RespuestaTecnica`.
- [ ] Los tests usan los nombres reales del código (`RespuestaTecnica`, `settings`, `crear_cadena_prompt`, `process_text`) y pasan la cadena por `template | ...`.
- [ ] Caso 1: con el modo mock, `process_text` devuelve una `RespuestaTecnica` con al menos una tecnología.
- [ ] Caso 2: si el modelo falla la 1ª vez y acierta la 2ª, devuelve una `RespuestaTecnica` con exactamente 2 llamadas al modelo.
- [ ] Caso 3: si el modelo falla siempre, devuelve `None`, se llamó 3 veces al modelo y quedó un log de error.
- [ ] Caso 4: una criticidad inválida da `ValidationError`.
- [ ] Caso 5: una lista de tecnologías vacía da `ValidationError`.
- [ ] La verificación del paso: `python -m pytest -v` (con `pytest` ya instalado en `.venv` desde `requeriments.txt`) → 5 tests `PASSED` y ningún error.
- [ ] El código sigue teniendo los **mismos nombres** de la tabla de `PLAN.md`; el único nombre nuevo es `ModeloFalsoPrueba` (ayudante de los tests).
- [ ] Cada bloque tocado tiene su comentario en español simple (`AGENTS.md`): docstring de archivo, docstring por test, comentarios del modelo falso y de la configuración.
- [ ] No se agregaron dependencias, clases ni archivos que la spec no pida (solo `pytest`, que ya figura en `requeriments.txt`; la clase `ModeloFalsoPrueba` es un ayudante de los tests).

## Commit sugerido

(lo completa `@spec-aplicar` al terminar)
