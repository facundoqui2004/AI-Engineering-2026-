"""El formulario que completa el modelo: define `AnalisisTecnico`.

Está al final del flujo: texto → prompt → modelo → AnalisisTecnico.
En TypeScript sería un esquema de Zod: define la forma de los datos y los valida.
"""

# Literal: el campo solo acepta uno de los textos permitidos.
from typing import Literal
# BaseModel: clase base de Pydantic. Field: reglas y descripción de cada campo.
from pydantic import BaseModel, Field


# El modelo devuelve los 5 campos ya validados; si falta o sobra algo, Pydantic tira ValidationError.
class AnalisisTecnico(BaseModel):
    """Esquema estructurado para la respuesta técnica del LLM."""

    # Tecnologías relevantes: la lista no puede venir vacía (en una lista, min_length = cantidad de items).
    tecnologias: list[str] = Field(
        description="Lista de tecnologías relevantes identificadas en el texto.",
        min_length=1,
    )

    # Criticidad: Literal limita a "bajo", "medio" o "alto" (como z.enum en Zod).
    nivel_de_criticidad: Literal["bajo", "medio", "alto"] = Field(
        description="Nivel de criticidad de la vulnerabilidad o problema identificado.",
    )

    # Resumen: texto de al menos 30 caracteres (unas 5 palabras).
    resumen: str = Field(
        description="Resumen conciso de la vulnerabilidad o problema identificado.",
        min_length=30,
    )

    # Puntos clave: la lista no puede venir vacía.
    puntos_clave: list[str] = Field(
        description="Lista de puntos clave que destacan los aspectos más importantes del problema.",
        min_length=1,
    )

    # Ejemplo práctico: texto de al menos 30 caracteres.
    ejemplo_practico: str = Field(
        description="Ejemplo práctico que ilustra la vulnerabilidad o problema identificado.",
        min_length=30,
    )
