from typing import Annotated, Literal
from pydantic import BaseModel, Field, StringConstraints

class RespuestaTecnica(BaseModel):
    """Esquema estructurado para la respuesta técnica del LLM."""
    tecnologias: list[str] = Field(
        description = "Lista de tecnologías relevantes identificadas en el texto.",
        min_items = 1,
    )

    nivel_de_criticidad: Literal["bajo", "medio", "alto"] = Field(
        description = "Nivel de criticidad de la vulnerabilidad o problema identificado.",
    )

    resumen: str = Field(
        description = "Resumen conciso de la vulnerabilidad o problema identificado.",
        min_length = 30,
    )

    puntos_clave: Annotated[list[str], StringConstraints(min_length=10)] = Field(
        description = "Lista de puntos clave que destacan los aspectos más importantes del problema.",
        min_items = 1,
    )

    ejemplo_practico: str = Field(
        description = "Ejemplo práctico que ilustra la vulnerabilidad o problema identificado.",
        min_length = 30,
    )