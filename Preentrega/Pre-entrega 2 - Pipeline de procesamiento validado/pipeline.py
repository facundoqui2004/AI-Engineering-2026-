"""Arma la cadena LCEL y la función async que analiza un texto.

Es el centro del flujo: texto → prompt → modelo → RespuestaTecnica.
Si el modelo completa mal el formulario, reintenta hasta 3 veces.
"""

# logging: escribe mensajes de éxito y error con niveles (como console.log en JS).
import logging

# BaseChatModel: tipo de los modelos de chat de LangChain.
from langchain_core.language_models.chat_models import BaseChatModel
# Runnable: tipo de las cadenas LCEL; se pueden invocar con invoke o ainvoke.
from langchain_core.runnables import Runnable
from templates import template
from llm import obtener_modelo
from models import RespuestaTecnica

# logger: guarda el registro de si el análisis salió bien o falló.
logger = logging.getLogger(__name__)


# 1) CADENA: prompt | modelo con formulario y reintentos.
def crear_cadena_prompt(modelo: BaseChatModel | None = None) -> Runnable:
    """Arma la cadena LCEL; si no recibe un modelo, usa el de config.py."""
    # Si no inyectan un modelo (por ejemplo un falso en los tests),
    # se elige según LLM_PROVIDER.
    
    if modelo is None:
        modelo = obtener_modelo()

    # with_structured_output obliga al modelo a llenar el formulario RespuestaTecnica.
   
    modelo_estructurado = modelo.with_structured_output(RespuestaTecnica)
    
    # with_retry reintenta hasta 3 veces si falla la validación (como un retry en JS).
    
    modelo_con_reintentos = modelo_estructurado.with_retry(stop_after_attempt=3)

    return template | modelo_con_reintentos


# 2) FUNCIÓN PRINCIPAL: recibe el texto y devuelve el análisis o None si falla.
async def process_text(texto: str, cadena: Runnable | None = None) -> RespuestaTecnica | None:
    """Analiza un texto con la cadena y devuelve RespuestaTecnica o None si falla."""
    try:
        # Si no le pasan una cadena armada (tests), se arma con el modelo configurado.
        if cadena is None:
            cadena = crear_cadena_prompt()

        # ainvoke es como invoke pero async: espera con await sin bloquear (igual que en JS).
        resultado = await cadena.ainvoke({"texto": texto})
        # Log de éxito: guarda un resumen de lo que devolvió el modelo.
        logger.info("Análisis completado con éxito: %s", resultado.resumen)
        return resultado
    except Exception as error:
        # Log de error: si falla la validación, la key o la red, no se cae el programa.
        logger.error("Error al analizar el texto: %s", error)
        return None
