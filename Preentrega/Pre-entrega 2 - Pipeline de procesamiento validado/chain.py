"""El centro del flujo: texto → prompt → modelo → AnalisisTecnico.

Tiene, en el orden en que se usan: el prompt, el modelo falso, la elección del modelo,
la cadena LCEL (prompt | modelo + reintentos) y la función async process_text().
Si el modelo completa mal el formulario, reintenta hasta 3 veces.
Las API keys salen siempre de config.py (nunca escritas acá).
"""

# logging: escribe mensajes de éxito y error con niveles (como console.log en JS).
import logging

# BaseChatModel: tipo común de todos los modelos de chat de LangChain.
from langchain_core.language_models.chat_models import BaseChatModel
# FakeListChatModel: modelo falso de LangChain para probar sin gastar tokens.
from langchain_core.language_models.fake_chat_models import FakeListChatModel
# ChatPromptTemplate: arma la lista de mensajes (system + human) que se le manda al modelo.
from langchain_core.prompts import ChatPromptTemplate
# Runnable: tipo de las cadenas LCEL; se pueden invocar con invoke o ainvoke.
# RunnableLambda: envuelve una función para que se pueda usar con el pipe `|`.
from langchain_core.runnables import Runnable, RunnableLambda
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from config import settings
from schemas import AnalisisTecnico

# logger: guarda el registro de si el análisis salió bien o falló.
logger = logging.getLogger(__name__)


# 1) PROMPT: instrucciones (system) y texto a analizar (human).
#    {texto} es un hueco que se completa al invocar la plantilla (como `${texto}` en JS).
template = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Sos un asistente técnico en Ingeniería de Software e IA. "
            "Analizá el texto técnico que te paso y respondé en el formato estructurado pedido: "
            "tecnologías, nivel de criticidad (bajo, medio o alto), resumen, puntos clave y ejemplo práctico. "
            "Sé claro, preciso y conciso.",
        ),
        ("human", "Analizá este texto técnico: {texto}"),
    ]
)


# 2) MODO FALSO: responde siempre un análisis de ejemplo, sin internet ni API key.
class ModeloFalso(FakeListChatModel):
    """Modelo de mentira para LLM_PROVIDER=mock: se comporta como un mock en Jest."""

    def with_structured_output(self, schema, **kwargs):
        """Devuelve un runnable que entrega siempre un análisis de ejemplo con la forma del schema."""
        ejemplo = {
            "tecnologias": ["Redis"],
            "nivel_de_criticidad": "alto",
            "resumen": "Redis no responde porque se llenó la memoria del servidor.",
            "puntos_clave": ["La memoria está llena", "El servicio quedó caído"],
            "ejemplo_practico": "Revisar maxmemory en redis.conf y borrar claves viejas.",
        }
        return RunnableLambda(lambda _entrada: schema(**ejemplo))


# 3) MODELO: elige OpenAI, Anthropic o el falso según LLM_PROVIDER y valida que esté la key.
def obtener_modelo() -> BaseChatModel:
    """Devuelve el modelo de chat que corresponde a LLM_PROVIDER."""
    # Modo falso: no pide key ni llama a internet.
    if settings.llm_provider == "mock":
        return ModeloFalso(responses=["mock"])

    # OpenAI: primero valida que la key esté configurada.
    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            raise ValueError("Falta configurar OPENAI_API_KEY en el .env")
        return ChatOpenAI(
            model=settings.model_name,
            temperature=settings.temperature,
            api_key=settings.openai_api_key.get_secret_value(),
            max_retries=3,  # reintentos de red del cliente (no es el .with_retry() de la cadena)
        )

    # Anthropic: primero valida que la key esté configurada.
    if settings.llm_provider == "anthropic":
        if not settings.anthropic_api_key:
            raise ValueError("Falta configurar ANTHROPIC_API_KEY en el .env")
        return ChatAnthropic(
            model=settings.model_name,
            temperature=settings.temperature,
            api_key=settings.anthropic_api_key.get_secret_value(),
            max_retries=3,  # reintentos de red del cliente (no es el .with_retry() de la cadena)
        )

    # Red de seguridad: config.py ya limita el proveedor con Literal, así que esto no debería pasar.
    raise ValueError(f"Proveedor de LLM desconocido: {settings.llm_provider}")


# 4) CADENA: prompt | modelo con formulario y reintentos.
def crear_cadena_prompt(modelo: BaseChatModel | None = None) -> Runnable:
    """Arma la cadena LCEL; si no recibe un modelo, usa el de config.py."""
    # Si no inyectan un modelo (por ejemplo un falso en los tests),
    # se elige según LLM_PROVIDER.
    if modelo is None:
        modelo = obtener_modelo()

    # with_structured_output obliga al modelo a llenar el formulario AnalisisTecnico.
    modelo_estructurado = modelo.with_structured_output(AnalisisTecnico)
    # with_retry reintenta hasta 3 veces si falla la validación (como un retry en JS).
    modelo_con_reintentos = modelo_estructurado.with_retry(stop_after_attempt=3)

    return template | modelo_con_reintentos


# 5) FUNCIÓN PRINCIPAL: recibe el texto y devuelve el análisis o None si falla.
async def process_text(texto: str, cadena: Runnable | None = None) -> AnalisisTecnico | None:
    """Analiza un texto con la cadena y devuelve AnalisisTecnico o None si falla."""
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
