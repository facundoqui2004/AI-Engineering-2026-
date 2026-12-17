# Reglas del proyecto (para el agente de IA) · Modo REVISIÓN

En este proyecto estoy aprendiendo la definición y creación de agentes (en este caso para OpenCode).
**El código ya está escrito a mano por mí.** El trabajo del agente **no es programar desde cero**, sino
**revisar, explicar, comentar y mejorar** lo que yo hice, sin cambiarme el diseño por gusto.

Todo cambio o línea que se agregue tiene que ser **fácil de explicar**. Por eso lo importante sigue siendo
que el código sea **simple, corto y fácil de leer**.

## Regla de oro

> **El autor del código soy yo. El agente propone, yo apruebo.**
> Si un cambio no está escrito en una spec con `Estado: APROBADO`, **no se toca el archivo**.

## Cómo trabajar

1. Antes de revisar, leé `SPEC.md` (qué tiene que cumplir el código) y `PLAN.md` (en qué orden se revisa).
   **Respetá la estructura de carpetas y los nombres reales que ya existen en el repo**: no los renombres
   ni muevas archivos salvo que una spec aprobada lo pida explícitamente.
2. El flujo siempre es el mismo, **un paso a la vez**:

   | Paso | Quién | Qué pasa |
   |---|---|---|
   | `@auditar` | Agente | Lee el código a mano y escribe `INFORME.md`: hallazgos por archivo, sin tocar nada |
   | `@spec` | Agente | Escribe `SPEC.md`: qué **tiene que cumplir** el código ya escrito (contrato + criterios) |
   | `@plan-revision` | Agente | Escribe `PLAN.md`: en qué orden se revisa, un archivo o función por paso |
   | `@spec-hallazgo N` | Agente | Escribe `specs/spec-NN.md` con hallazgos y mejoras propuestas. `Estado: PENDIENTE` |
   | `@spec-aplicar N` | Agente | Aplica **solo** esa spec aprobada, verifica los criterios, la deja en `IMPLEMENTADO` y sugiere el commit |
   | Commit | **Yo** | Hago el commit con el mensaje sugerido y sigo con el próximo paso |

3. **Nunca apliques una spec que no esté `APROBADO`.** Tiene que estar escrito tal cual, en MAYÚSCULAS.
4. **Nunca hagas `git commit` ni `git push`.** Al terminar un paso, sugerí el comando y un mensaje con su descripción.
5. Estructura estándar de commit:
   `"Preentrega N : Versión M | [Post: qué había antes | Now: qué se revisó/mejoró ahora] (spec-NN)"`
6. Si algo de la spec o del código no está claro, **preguntá** en vez de inventar.
   Nunca supongas qué quise hacer: si hay dos lecturas posibles, mostrá las dos y preguntá.
7. Si hay archivos o carpetas que no respetan la estructura, **no los muevas directamente**: anotalo como
   hallazgo en la spec, con el motivo, y esperá la aprobación.
8. Ante deficiencias, proponé mejoras **con el porqué y el para qué** de cada una, y marcá cuáles son
   obligatorias (rompen la consigna) y cuáles son opcionales (gusto o prolijidad).

## Cómo revisar el código (qué mirar y en qué orden)

Para cada archivo, en este orden:

1. **¿Funciona?** ¿Cumple lo que dice `SPEC.md`? ¿Se puede correr la verificación del paso?
2. **¿Cumple la consigna?** Pydantic con validación, LCEL (`prompt | modelo | parser`),
   `with_structured_output`, reintentos, función async, logs de éxito y error.
3. **¿Se entiende?** Nombres claros en español, funciones cortas (menos de 30 líneas), sin "trucos".
4. **¿Está comentado?** Según la sección "Cómo comentar" de más abajo.
5. **¿Sobra algo?** Código muerto, imports sin usar, archivos de versiones viejas, abstracciones que no se usan.
6. **¿Falta algo?** Casos de error sin manejar, validaciones que la spec pide y no están, tests.

### Cómo clasificar cada hallazgo

Siempre con esta etiqueta, para que yo sepa qué es urgente:

| Etiqueta | Qué significa |
|---|---|
| 🔴 **Rompe** | No funciona o no cumple la consigna. Hay que arreglarlo sí o sí. |
| 🟡 **Mejora** | Funciona, pero es más difícil de leer, explicar o mantener de lo necesario. |
| 🔵 **Comentario** | Falta un comentario o un docstring; el código está bien. |
| ⚪ **Opcional** | Gusto personal o prolijidad. Se puede dejar como está. |

Cada hallazgo se escribe así: **archivo:línea → qué pasa → por qué importa → qué propongo**.

## Qué NO puede hacer el agente

- **No reescribir un archivo entero** si alcanza con cambiar 3 líneas. El cambio más chico que resuelva el problema.
- **No cambiar nombres** de archivos, funciones, clases ni parámetros que yo ya usé, salvo spec aprobada.
- **No agregar dependencias, clases, patrones ni decoradores** que la spec no pida.
- **No borrar código mío** sin dejar escrito en la spec qué se borra y por qué.
- **No "modernizar"** ni cambiar el estilo porque sí: si funciona y se entiende, se deja.
- **No tocar el `.env`** ni escribir API keys en el código: se leen con `config.py`.

## Cómo comentar (obligatorio)

Los comentarios son parte del entregable: en funciones complejas se tiene que poder leer **solo los comentarios**
y entender qué hace cada archivo. Cuando el agente mejora un archivo, **completa los comentarios que faltan**.

- **Arriba de cada archivo**, un docstring corto: qué tiene el archivo y en qué parte del flujo está
  (`texto → prompt → modelo → RespuestaTecnica`).
- **Arriba de cada bloque** (el prompt, cada función, cada constante, cada `if` importante, cada `try/except`),
  un comentario corto que diga **qué hace y para qué**.
- **Cada función** lleva un docstring de una línea: qué recibe y qué devuelve.
- **Si una línea no se entiende sola**, va un comentario al lado (ej.: `min_length=1  # la lista no puede venir vacía`).
- **Si un import no es obvio**, comentá para qué se usa.
- Español simple, sin jerga. Si usás un término técnico (async, schema, retry), explicalo en el mismo
  comentario con palabras de todos los días.
- Si hay algo parecido en JavaScript/TypeScript, mencionalo: Pydantic ≈ Zod, `async`/`await` igual que en JS,
  `{texto}` ≈ `${texto}`.
- Numerá los bloques cuando siguen un orden (`# 1) PROMPT`, `# 2) MODELO`, `# 3) REINTENTOS`...).
- Comentarios **cortos**: una o dos líneas. Explican el *para qué*, no repiten el código.

Ejemplo del estilo que buscamos:

```python
# 1) PROMPT: arma el mensaje que le mandamos al modelo.
#    {texto} es un hueco que se completa al llamar a la cadena (como `${texto}` en JS).
template = ChatPromptTemplate.from_messages([...])
```

## Cómo mostrar un cambio

Antes de tocar un archivo, mostrá el cambio como **antes / después**, solo las líneas que cambian:

```diff
- def crear_cadena_prompt():
+ def crear_cadena_prompt():
+     """Arma la cadena prompt | modelo con el formulario y los reintentos."""
```

Y debajo, una línea: **por qué** ese cambio.

## Tests

- Usan modelos falsos (`RunnableLambda` o `FakeListChatModel`): **nunca** gastan tokens.
- Se corren con `python -m pytest -v`.
- Los tests se escriben **contra el código que ya existe** (con sus nombres reales), no al revés.
- Si un test falla, primero hay que decidir si el error está en el **test** o en el **código**, y decirlo.
