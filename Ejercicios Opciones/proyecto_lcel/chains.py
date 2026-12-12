# chains.py: Importá el prompt y el modelo de la factory para armar la cadena con LCEL (prompt | model | StrOutputParser()).

from langchain_core.output_parsers import StrOutputParser
from fabrica import crear_modelo
from prompts import obtener_prompt

def build_chain(prompt_name: str, proveedor: str | None = None):
    prompt = obtener_prompt(prompt_name)
    model = crear_modelo(proveedor)
    parser = StrOutputParser()
    return prompt | model | parser
