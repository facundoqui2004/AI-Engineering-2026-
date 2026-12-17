# PLAN · Revisión del pipeline (paso a paso)

> El **plan de revisión** dice **en qué orden** se revisa lo que pide `SPEC.md`.
> Cada paso toca **un archivo o una función** y tiene una **verificación**: no se pasa al siguiente
> hasta que la verificación da bien. Así, si algo falla, sabemos exactamente en qué paso fue.
>
> Cada paso tiene su spec en `specs/spec-NN.md` (hallazgos + mejoras + criterios).
> Se trabaja así: `@spec-hallazgo N` → yo apruebo (`Estado: APROBADO`) → `@spec-aplicar N` → commit → siguiente paso.

## Punto de partida: el código a mano

No se arranca de cero ni se borra nada: se parte de **lo que ya escribí**.
El agente **relee la carpeta** antes de empezar; si algo no coincide con esta tabla, manda el repo.

| Archivo actual | Qué se hace | Por qué |
|---|---|---|
| `config.py` | 🔍 Se **revisa** | Que lea el `.env` y que las keys sean `SecretStr` (R3, R8) |
| `schemas.py` | 🔍 Se **revisa** y ✏️ se completa la validación si falta | Es el corazón de la consigna (R1) |
| `chain.py` (prompt) | 🔍 Se **revisa** | *system* + *human* con `{texto}` (R2) |
| `chain.py` (modelo) | 🔍 Se **revisa** y ✏️ se agrega el modo falso si no está | Permite probar sin gastar tokens (R3) |
| `chain.py` (cadena) | 🔍 Se **revisa** y ✏️ se completan reintentos / async / logs | Es donde está casi toda la consigna (R4-R7) |
| `main.py` | 🔍 Se **revisa** | Que se pueda correr y muestre el JSON |
| `requirements.txt` | ✏️ Se **corrige** (codificación / nombre / librerías faltantes) | Hoy no se puede instalar tal cual (R10) |
| `README.md` | ✏️ Se **completa** | Cómo correrlo + ejemplo de salida (R10) |
| `tests/`, `pytest.ini` | 🆕 **Nuevos** | Los casos de prueba de `SPEC.md` (R5) |
| `.gitignore` | ✏️ Se le agrega `.pytest_cache/` | Para no subir basura |
| `.env`, `.venv/` | 🚫 **No se tocan** | Son míos y son locales |

## Cómo queda la carpeta al final

```
pre-entrega-2/
├── config.py           ♻️ de la pre-entrega 1, sin cambios
├── schemas.py          ✏️ el formulario AnalisisTecnico (Pydantic)
├── chain.py            🆕 prompt | modelo + reintentos + process_text()
├── main.py             ✏️ el ejemplo que se puede correr
├── tests/
│   ├── __init__.py     🆕 vacío (le dice a Python que es una carpeta de código)
│   └── test_chain.py   🆕 los tests, con modelos falsos
├── pytest.ini          🆕 le dice a pytest dónde buscar el código
├── requirements.txt    ✏️ + langchain-openai, langchain-anthropic, pytest
├── .env.example        ♻️ sin cambios
├── .env                ♻️ sin cambios (¡nunca se sube!)
├── .gitignore          ✏️ + .pytest_cache/
├── specs/              🆕 spec-01.md … spec-08.md: una spec por paso, con sus criterios
├── SPEC.md · PLAN.md · AGENTS.md · .opencode/   (para trabajar con IA)
└── README.md           ✏️ cómo correrlo + ejemplo de salida JSON

```

## Nombres que ya existen (NO cambiarlos)

Esta tabla es al revés que en un proyecto nuevo: **no dice qué nombres inventar, sino cuáles respetar**,
porque son los que yo ya usé y los que los tests tienen que buscar.

| Archivo | Nombre actual | Qué es |
|---|---|---|
| `config.py` | `Settings` / `settings` | Lee el `.env` (proveedor y keys) |
| `schemas.py` | `AnalisisTecnico` | El formulario Pydantic |
| `chain.py` | `template` | La plantilla del mensaje |
| `chain.py` | `obtener_modelo()` | Elige el modelo según `LLM_PROVIDER` |
| `chain.py` | `crear_cadena_prompt()` / `process_text()` | Arma la cadena LCEL / analiza un texto |
| `main.py` | `main()` | El ejemplo que se corre |

> Si un nombre hay que cambiarlo sí o sí (porque rompe algo), va **como hallazgo en la spec**,
> con el motivo, y lo apruebo yo. Nunca se renombra de una.

## Qué pide la consigna y dónde se revisa

| La consigna pide | Requisito | Dónde se revisa | Paso |
|---|---|---|---|
| Esquema Pydantic con validación | R1 | `schemas.py` | 3 |
| Cadena LCEL con `with_structured_output` | R4 | `chain.py` | 6 |
| Reintentos si falla la validación | R5 | `chain.py` | 6 |
| Función async con logs de éxito y error | R6, R7 | `chain.py` | 6 |
| Script de prueba | — | `main.py` | 7 |
| Tests | R5 | `tests/test_chain.py` | 8 |
| README con ejemplo de salida JSON | R10 | `README.md` | 9 |

## Pasos

Para cada paso: `@spec-hallazgo N` → aprobar la spec → `@spec-aplicar N` → commit.
El agente marca `[x]` cuando el paso pasó todos sus criterios.

- [x] **Paso 1 · Auditoría general (sin tocar nada)**
  - Spec: `specs/spec-01.md`
  - Correr `@auditar`: leer todos los archivos y escribir `INFORME.md` con los hallazgos
    clasificados (🔴 Rompe / 🟡 Mejora / 🔵 Comentario / ⚪ Opcional), archivo por archivo.
  - No se modifica ni un archivo de código en este paso.
  - Verificar: `INFORME.md` existe y tiene al menos un hallazgo por archivo de `SPEC.md` §6.

- [x] **Paso 2 · El entorno y las dependencias (`requirements.txt`, `.gitignore`)**
  - Spec: `specs/spec-02.md`
  - Corregir `requirements.txt` (hoy está en una codificación que `pip` no lee) y dejar solo lo que hace falta:
    `langchain-openai`, `langchain-anthropic`, `pydantic-settings`, `python-dotenv`, `pytest`.
  - Agregar `.pytest_cache/` al `.gitignore`.
  - Verificar: `pip install -r requirements.txt` termina sin error.

- [x] **Paso 3 · El formulario (`schemas.py`)**
  - Spec: `specs/spec-03.md`
  - Revisar que cada campo tenga su regla (lista no vacía, criticidad limitada a los valores permitidos,
    resumen con largo mínimo) y que cada uno tenga su comentario.
  - Verificar: `python -c "from schemas import AnalisisTecnico; AnalisisTecnico(...)"` con un
    valor inválido → `ValidationError`.

- [x] **Paso 4 · El prompt (`template` en `chain.py`)**
  - Spec: `specs/spec-04.md`
  - Revisar que haya mensaje *system* (instrucciones) y *human* con el hueco `{texto}`, y comentarlo.
  - Verificar: `python -c "from chain import template; print(template.invoke({'texto':'Redis no responde'}).to_string())"` → muestra los 2 mensajes.

- [x] **Paso 5 · El modelo (`obtener_modelo()` en `chain.py`, `config.py`)**
  - Spec: `specs/spec-05.md`
  - Revisar la elección por `LLM_PROVIDER`, que las keys salgan de `config.py` y que exista un
    **modo falso** (`mock`) para probar sin gastar.
  - Verificar: con `LLM_PROVIDER=mock` en el `.env`, `python -c "from chain import obtener_modelo; print(obtener_modelo())"` no pide key.

- [x] **Paso 6 · La cadena, los reintentos y el async (`chain.py`)**
  - Spec: `specs/spec-06.md`
  - El paso más importante: revisar `prompt | modelo.with_structured_output(...)`, `.with_retry()` hasta 3 intentos,
    la función async que devuelve el análisis o `None`, y los logs de éxito y error.
  - Verificar: `python -c "import asyncio; from chain import *; ..."` devuelve el esquema y loguea.

- [x] **Paso 7 · El ejemplo (`main.py`)**
  - Spec: `specs/spec-07.md`
  - Revisar que analice un log de ejemplo e imprima el resultado como JSON legible.
  - Verificar: `python main.py` → muestra el JSON con todos los campos.

- [ ] **Paso 8 · Los tests (`tests/`, `pytest.ini`)**
  - Spec: `specs/spec-08.md`
  - Correr `@testear`: un test por cada caso de prueba de `SPEC.md` §7, con modelos falsos y
    **usando los nombres reales del código**.
  - Verificar: `python -m pytest -v` → todos pasan.

- [x] **Paso 9 · El README**
  - Spec: `specs/spec-09.md`
  - Completar instalación, cómo correrlo, variables del `.env` y un ejemplo de salida JSON.
  - Verificar: seguir el README en una carpeta nueva y que funcione.

- [x] **Paso 10 · Cierre: repaso de comentarios**
  - Spec: `specs/spec-10.md`
  - Recorrer todos los archivos tocados y comprobar que leyendo **solo los comentarios** se entiende el flujo.
  - Verificar: tabla final archivo → ¿se entiende solo con comentarios? → ✅ / ❌.
