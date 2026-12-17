# Reglas del proyecto (Para el agente de IA)

En este proyecto estoy aprendiendo la definicion y creacion de agentes en este caso para opencode, cada cambio o linea que se agregue tiene que ser **facil de explicar**. Por eso lo importante de este codigo es que  sea **simple, corto y facil de leer**

## Cómo trabajar

1. Antes de programar, leé `SPEC.md`  (que hayh que hacer) y `PLAN.md` (en qué orden).
    **Respetá la carpeta y los nombres de archivos, funciones y parámetros que figuran en `PLAN.md`**: no inventes otros ni agregues archivos que estén ahí.
2. El flujo siempre es el mismo, **un paso a la vez**:
    | Paso | Quién | Qué Pasa |
    |---|---|---|
    | `@plan` | Agente | Escribre `PLAN.md` (conviene conversalo antes en modo Plan) |
    | `@spec-paso N` |  Agente | Escribe `speecs/spec-NN.md` con sus criterios de aceptación. `Estado: PENDIENTE` |
    | `@spec-implement N` | Agente | Implementa **solo** esa spec, verifica los criterios, la deja en  `IMPLEMENTADO` y sugiere el commit |
    | Commit | **Yo** | Hace el commit con el mensaje sugerido y sigue con  el proximo paso |

3. **Nunca implementes un spect que no esté `APROBADO`.** Asegurando que se escriba tal cual, en MAYUSCULAS.
4. **Nunca hagas `git commit` ni `git push`.** Al terminar un paso, sugerí el comando y un mensaje con su descripción.
5. Sugiere un estructura estandariaza de comitt "Preentrega N : Versión M | [Post : Que se hizo antes  | Now: Que se implemento ahora](Esto en palabras resumidas)"
6. Si algo de la spec no está claro, **preguntá** en vez de invertar.
7. En base al incumplimiento de estructura y carpetas ineceserias tenes la posibilidad de mover los archivos y adaptardelos a la estructura de `PLAN.md`.
8. Ante deficiencias en el codigo proponer mejoras adicionales en cada spec con un aprobar  si es necesario y el porque y para que de esa implementación


## Como escribir el código
- Python 3.12+, async (`async def` / `await`), Pydantic para los datos, LangChain con LCEL (`prompt | modelo | parser`).
- **Lo más simple que funcione.** Nada de clases, patrones, decoradores ni dependencias que la spec no pida.
- Funciones cortas (menos de 30 líneas), con nombres claros en español.
- Nada de "trucos": si una línea hace muchas cosas, partila en varias.
- Nunca escribas API keys en el código: se leen del `.env` con `config.py`.

## Como comentar (obligatorio)

En funciones complejas se tiene que poder leer **solo los comentarios** y entender que hace cada archivo.

- **Arriba de cada archivo**, un docstring corto: qué tiene el archivo y en qué parte del flujo está (`texto → prompt → modelo → AnalisisTecnico`).
- **Arriba de cada bloque** (el prompt, cada función, cada constante, cada `if` importante, cada `try/except`), un comentario corto que diga **qué hace y para qué**.
- **Cada función** lleva un docstring de una línea: qué recibe y qué devuelve.
- **Si una línea no se entiende sola**, va un comentario al lado (ej.: `min_length=1  # la lista no puede venir vacía`).
- **Si un import no es obvio**, comentá para qué se usa.
- Español simple, sin jerga. Si usás un término técnico (async, schema, retry), explicalo en el mismo comentario con palabras de todos los días.
- Si hay algo parecido en JavaScript/TypeScript, mencionalo (los alumnos vienen de JS): Pydantic ≈ Zod, `async`/`await` funcionan igual que en JS, `{texto}` ≈ `${texto}`.
- Numerá los bloques cuando siguen un orden (`# 1) PROMPT`, `# 2) MODELO`, `# 3) REINTENTOS`...).
- Comentarios **cortos**: una o dos líneas. Explican el *para qué*, no repiten el código.

Ejemplo del estilo que buscamos:

```python
# 1) PROMPT: arma el mensaje que le mandamos al modelo.
#    {texto} es un hueco que se completa al llamar a la cadena (como `${texto}` en JS).
prompt = ChatPromptTemplate.from_messages([...])
```

## Tests

- Usan modelos falsos (`RunnableLambda` o `FakeListChatModel`): **nunca** gastan tokens.
- Se corren con `python -m pytest -v`.

