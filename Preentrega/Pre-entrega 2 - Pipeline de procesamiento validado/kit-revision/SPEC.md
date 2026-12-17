# SPEC · Revisión del pipeline de procesamiento validado

> Una **spec** (especificación) describe **qué** tiene que cumplir el programa, en palabras simples.
> En este proyecto el código **ya está escrito a mano**: esta spec es el **contrato contra el que se revisa**.
> No describe cómo programarlo: describe qué tiene que pasar para que yo pueda decir "esto está bien".

## 1. Objetivo

Revisar el pipeline que escribí a mano (texto técnico → análisis validado) y dejarlo **correcto, simple,
comentado y explicable**, sin cambiar su diseño salvo que haga falta para cumplir la consigna.

El resultado de la revisión son tres cosas:
1. Un **informe de hallazgos** (`INFORME.md`).
2. Un **código mejorado**, con el cambio más chico posible y todos sus comentarios.
3. **Tests** que prueben que lo que dice esta spec se cumple de verdad.

## 2. Entrada de la revisión

El código tal como está hoy en el repo:

```
main.py
src/config.py
src/schemas/models.py
src/prompts/templates.py
src/client/llm.py
src/chains/pipeline.py
requeriments.txt
README.md
```

> Si algún archivo cambió de lugar o de nombre, el agente **relee la carpeta** antes de revisar:
> manda la realidad del repo, no esta lista.

## 3. Qué tiene que cumplir el código (contrato)

| # | Requisito | Cómo se comprueba |
|---|---|---|
| R1 | Hay un esquema Pydantic con los campos del enunciado y **validación real** | Crear uno con un valor inválido tiene que dar `ValidationError` |
| R2 | El prompt es un `ChatPromptTemplate` con mensaje *system* y *human* con el hueco `{texto}` | `template.invoke({"texto": "..."})` muestra los 2 mensajes |
| R3 | El modelo se elige según `LLM_PROVIDER` del `.env` (`openai`, `anthropic`, `mock`) | Cambiar el `.env` cambia el modelo, sin tocar código |
| R4 | La cadena es LCEL (`prompt \| modelo`) con `with_structured_output(<esquema>)` | La cadena devuelve una instancia del esquema, no un texto |
| R5 | Si el modelo completa mal el formulario, **reintenta hasta 3 veces** (`.with_retry()`) | Test: falla la 1ª vez, bien la 2ª → devuelve resultado |
| R6 | Hay una función **async** principal que recibe un texto y devuelve el análisis o `None` | `await` sobre ella con un texto devuelve el esquema |
| R7 | Escribe **log de éxito y de error**, y nunca rompe el programa | Con key inválida o sin internet: log de error y `None` |
| R8 | Las API keys salen del `.env` vía `config.py`, nunca están en el código | `grep` de "sk-" en el código no encuentra nada |
| R9 | Cada archivo y cada función tienen sus comentarios según `AGENTS.md` | Leyendo solo los comentarios se entiende el archivo |
| R10 | `requeriments.txt` instala en una carpeta limpia y el `README.md` se puede seguir | Seguir el README en una carpeta nueva y que funcione |

## 4. Cómo funciona (flujo esperado)

```
texto → prompt → modelo (con el formulario) → análisis validado
```

Si el resultado no valida, se reintenta; si sigue fallando, se loguea el error y se devuelve `None`.

## 5. Qué pasa si algo falla

| Situación | Qué tiene que hacer el programa |
|---|---|
| El modelo completa mal el formulario | Reintenta hasta **3 veces** (`.with_retry()`) |
| Sigue fallando después de 3 intentos | Log de error y devuelve `None` |
| API key inválida, sin crédito o sin internet | Log de error y devuelve `None` (no se cae) |
| Falta una variable en el `.env` | Mensaje claro al arrancar, no un stacktrace |

## 6. Qué se revisa en cada archivo

| Archivo | Qué se espera encontrar |
|---|---|
| `src/config.py` | Lee el `.env` (proveedor + keys), con las keys como `SecretStr` |
| `src/schemas/models.py` | El esquema Pydantic con validación (R1) |
| `src/prompts/templates.py` | El prompt con *system* + *human* y `{texto}` (R2) |
| `src/client/llm.py` | La elección de modelo según `LLM_PROVIDER`, incluido el modo falso (R3) |
| `src/chains/pipeline.py` | La cadena LCEL, los reintentos y la función async con logs (R4-R7) |
| `main.py` | Un ejemplo que se puede correr e imprime el resultado |
| `tests/` | Un test por cada caso de prueba de la sección 7 |
| `README.md` | Cómo instalarlo, cómo correrlo y un ejemplo de salida JSON |

## 7. Casos de prueba

1. Con el modelo falso, devuelve un análisis válido con al menos una tecnología.
2. Si el modelo responde mal la primera vez y bien la segunda, reintenta y devuelve el resultado.
3. Si el modelo responde siempre mal, devuelve `None` sin romper el programa.
4. Un valor fuera de los permitidos en el campo de criticidad da `ValidationError`.
5. Una lista de tecnologías vacía da `ValidationError`.

## 8. Fuera de alcance de la revisión

- No se rediseña la arquitectura de carpetas (`src/...` se respeta tal como está).
- No se agregan funcionalidades nuevas que la consigna no pida.
- No se cambian nombres de funciones ni clases por gusto.
- No se guarda nada en base de datos, no hay interfaz web ni API.
- No se tocan `.env` ni `.venv`.

El orden en que se revisa cada archivo y los pasos están en [`PLAN.md`](./PLAN.md).
Las reglas de cómo revisar, comentar y aprobar están en [`AGENTS.md`](./AGENTS.md).
