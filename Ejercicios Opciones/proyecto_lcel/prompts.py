#Aca tengo que definir el ChatPromptTemplate.from_messages con los roles (system y human) yla viariable de contexto que se va a pasar al prompt.

from langchain_core.prompts import ChatPromptTemplate

prompt_respuesta = ChatPromptTemplate.from_messages([
    ("system", "Sos un asistente técnico. Responde con un nivel {nivel}, de forma concisa y estructurada. No inventes información. Si no sabes la respuesta, decilo."),
    ("human", "{pregunta}"),
])

prompt_resumen = ChatPromptTemplate.from_messages([
    ("system", "Resumí el siguiente testo exactamente en este: {formato}"),
    ("human", "{texto} ")
])

prompts = {
    "respuesta": prompt_respuesta,
    "resumen": prompt_resumen
}

def obtener_prompt(nombre: str) -> ChatPromptTemplate:
    if nombre not in prompts:
        raise ValueError(f"Prompt '{nombre}' no encontrado. Los prompts disponibles son: {list(prompts.keys())}")
    return prompts[nombre]
