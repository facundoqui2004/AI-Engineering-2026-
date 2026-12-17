from src.prompts.templates import template
from src.client.llm import obtener_modelo
from src.schemas.models import RespuestaTecnica

def crear_cadena_prompt():
    modelo = obtener_modelo()
    modelo_estructurado = modelo.with_structured_output(RespuestaTecnica)

    return template | modelo_estructurado