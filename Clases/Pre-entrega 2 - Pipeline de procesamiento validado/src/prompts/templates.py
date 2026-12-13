from langchain_core.prompts import ChatPromptTemplate

template = ChatPromptTemplate.from_messages(
    [
    ("system", "Sos un asistente tecnico en Ingenieria de Software e IA, Explica el concepto solicitado de manera clara, precisa y consisa, en el formato estructurado requerido"), 
    ("human", "Explicame el siguiente concepto: {tema}"),
    ]
)