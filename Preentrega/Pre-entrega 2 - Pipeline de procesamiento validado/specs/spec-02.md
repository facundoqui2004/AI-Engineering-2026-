# spec-02 · El entorno y las dependencias (`requeriments.txt`, `.gitignore`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambio yo) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 2 · **Archivos que toca:** `requeriments.txt`, `.gitignore` · **Requisitos de SPEC.md:** R10 (instalación limpia)

## Qué hace hoy este código

`requeriments.txt` es un `pip freeze` de 45 líneas guardado en UTF-16 LE con BOM y saltos CRLF (lo que genera
`pip freeze > requeriments.txt` en PowerShell). Incluye las librerías que usa el proyecto, sus dependencias
transitivas, algunos paquetes que el código no importa y no incluye `pytest`.
`.gitignore` tiene 3 líneas (`.env`, `.venv`, `__pycache__/`), sin salto de línea final y sin `.pytest_cache/`.

## Comprobación hecha (no supuesta)

Corrido con el pip del `.venv` (pip 26.3.1, Python 3.15.3):

```
pip install --dry-run --ignore-installed --target <carpeta temporal> -r requeriments.txt
→ exit 0; "Would install ... 45 paquetes ... zstandard-0.26.0"
pip show pytest → WARNING: Package(s) not found: pytest
pip index versions httpcore2 / httpx2 / meteorjson / langchain-protocol → los 4 existen en PyPI
```

**Consecuencia importante:** en este entorno `pip` **sí** lee el archivo UTF-16 (detecta el BOM) y los 4
paquetes "raros" **sí** existen. O sea que el hallazgo 30-31 del `INFORME.md` ("no lo lee" / "no existen") es
inexacto. Lo que realmente falta es `pytest`; lo demás es formato y prolijidad.

## Hallazgos

| # | Etiqueta | Línea | Qué pasa | Por qué importa |
|---|---|---|---|---|
| 1 | 🔴 Rompe | `requeriments.txt:1-45` | No incluye `pytest` | `PLAN.md` paso 8 y `SPEC.md` §7 piden correr `python -m pytest -v`; hoy pytest no está en `.venv` y una instalación limpia desde este archivo no lo trae. No se pueden cumplir los tests (R10) |
| 2 | 🟡 Mejora | `requeriments.txt:1` (bytes `255,254`) | Está en UTF-16 LE con BOM y saltos CRLF | `pip` lo lee, pero git puede tratarlo como binario (no muestra diff), y editores/README muestran texto raro. Un archivo de texto del repo va en UTF-8 con saltos LF |
| 3 | 🟡 Mejora | `requeriments.txt:8,11,13,21,23` | Trae paquetes que el código no importa: `dotenv` 0.9.9 (no es `python-dotenv`), `httpcore2`, `httpx2`, `langchain-protocol`, `meteorjson`; y en general las 45 líneas del árbol transitivo | Arrastra dependencias ajenas a la consigna (más descarga, más superficie de error, más difícil de explicar). Las transitivas se instalan solas: basta listar las directas |
| 4 | 🟡 Mejora | `.gitignore:1-3` | Falta `.pytest_cache/` | Al correr pytest (paso 8) se crea esa carpeta y queda como archivo sin seguimiento en `git status` |
| 5 | ⚪ Opcional | `.gitignore:3` | No termina en salto de línea (últimos bytes `...95,95,47`) | Prolijidad; evita ruido al agregar líneas |
| 6 | ⚪ Opcional (requiere tu OK) | nombre `requeriments.txt` | Tiene tipeo (`requeriments` por `requirements`); `README.md:24` dice `requirements.txt` | Hoy no coinciden. Renombrar un archivo tuyo necesita tu aprobación explícita (`AGENTS.md` regla 7). **Se propone NO renombrar** y corregir el README en el paso 9 |

## Cambios propuestos

### 1, 2, 3 y 4 · Reescribir `requeriments.txt` en UTF-8 (obligatorio + mejoras)

Es el único caso en que "el cambio más chico" es reescribir el archivo entero: está en otra codificación y
sobra casi todo. Se borran las 45 líneas actuales y quedaría así (UTF-8 sin BOM, saltos LF):

```diff
- annotated-types==0.8.0
- anthropic==2.20.0
- ... (45 líneas en UTF-16 LE, con httpcore2, httpx2, meteorjson, langchain-protocol, dotenv y sin pytest)
- zstandard==0.26.0
+ # Dependencias directas del proyecto. Se instalan con: pip install -r requeriments.txt
+ langchain-openai
+ langchain-anthropic
+ pydantic-settings
+ python-dotenv
+ pytest
```

**Por qué:** `pytest` falta y el resto es árbol transitivo o paquetes ajenos; UTF-8 LF es el formato normal de texto.
**Para qué:** que `pip install -r requeriments.txt` funcione en una carpeta limpia (R10) y que los tests del paso 8 puedan correr.

### 5 y 6 · `.gitignore`

```diff
  .env
  .venv
  __pycache__/
+ .pytest_cache/
```
(además, el archivo termina en salto de línea)

**Por qué:** evita que la caché de pytest aparezca como archivo sin seguimiento.
**Para qué:** que `git status` solo muestre cambios reales y no basura de los tests.

### 6 · Renombrar `requeriments.txt` → `requirements.txt` (opcional, NO se hace si no lo pedís)

**No se propone hacerlo en este paso.** Si lo aprobás, cambia el nombre del archivo, la verificación de
`PLAN.md:98`, la referencia del `README.md:24` (paso 9) y el hallazgo 33 de `INFORME.md`. Como `PLAN.md`
nombra `requeriments.txt` en el paso 2 y en la verificación, el camino más corto es dejarlo como está y
arreglar el texto del README en el paso 9.

## Lo que NO se toca en este paso

- **No se renombra `requeriments.txt`** (salvo que lo pidas explícitamente por la fila 6).
- **No se fijan versiones (`==`)**: se dejan los 5 nombres sin pin. Si querés reproducibilidad exacta, se pide en otra spec.
- **No se toca `.env` ni `.venv/` a mano.** El comando de verificación puede correrse con `--dry-run` para no modificar `.venv`; si se corre sin `--dry-run`, instala `pytest` en `.venv`, que es lo que pide el plan.
- **No se desinstala nada** de `.venv` (los paquetes que ya están no se tocan).
- **No se tocan** `src/…`, `main.py`, `README.md` (paso 9), `INFORME.md` ni `SPEC.md`/`PLAN.md`/`AGENTS.md`.
- **No se crean** `tests/` ni `pytest.ini` (paso 8).

## Criterios de aceptación

- [x] `requeriments.txt` está en UTF-8 sin BOM, con saltos LF, y tiene el comentario de cabecera.
- [x] `requeriments.txt` lista solo las 5 dependencias directas: `langchain-openai`, `langchain-anthropic`, `pydantic-settings`, `python-dotenv`, `pytest`.
- [x] Ya no aparecen en `requeriments.txt` `httpcore2`, `httpx2`, `meteorjson`, `langchain-protocol` ni `dotenv`.
- [x] `.gitignore` tiene `.pytest_cache/` además de `.env`, `.venv`, `__pycache__/`, y termina en salto de línea.
- [x] El nombre `requeriments.txt` no cambió.
- [x] La verificación del paso: `pip install -r requeriments.txt` → termina sin error (alternativa sin tocar `.venv`: `pip install --dry-run -r requeriments.txt` → exit 0 y muestra `pytest` entre lo que instalaría).
- [x] El código sigue teniendo los **mismos nombres** de la tabla de `PLAN.md` (`Settings`, `settings`, `RespuestaTecnica`, `template`, `obtener_modelo`, `crear_cadena_prompt`, `main`), y no se modificó ningún archivo de código.
- [x] Cada bloque tocado tiene su comentario en español simple (`AGENTS.md`): `requeriments.txt` lleva su comentario de cabecera (`.gitignore` no lleva porque es una lista de rutas).
- [x] No se agregaron dependencias, clases ni archivos que la spec no pida.

## Nota sobre el `INFORME.md`

Los hallazgos 30 y 31 dicen que `pip` no lee UTF-16 y que los paquetes no existen. En este entorno
(pip 26.3.1) sí los lee y los paquetes sí existen. No se corrige acá porque `INFORME.md` no es archivo de
este paso; si querés, se aclara en la spec del paso de cierre o en una spec chica.

## Commit sugerido

```bash
git add requeriments.txt .gitignore specs/spec-02.md PLAN.md INFORME.md
git commit -m "Preentrega 2 : Versión 1 | Post: requeriments.txt en UTF-16 con 45 paquetes y sin pytest | Now: requeriments.txt en UTF-8 con las 5 dependencias directas y .gitignore con .pytest_cache/ (spec-02)"
```

**Descripción:** se reescribió `requeriments.txt` en UTF-8 con LF y solo las 5 dependencias directas
(`langchain-openai`, `langchain-anthropic`, `pydantic-settings`, `python-dotenv`, `pytest`).
Se agregó `.pytest_cache/` al `.gitignore` y su salto de línea final. No se tocó el código.
