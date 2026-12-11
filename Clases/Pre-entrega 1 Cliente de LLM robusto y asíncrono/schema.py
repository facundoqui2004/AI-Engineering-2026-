from typing import Annotated, Literal
from pydantic import BaseModel, Field, StringConstraints
#StringConstraints: Clase que permite definir restricciones para cadenas de texto, como longitud mínima y máxima, patrones de expresión regular, etc.

NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1), Field(description="Cadena de texto no vacía")]
#Strip_whitespace: Elimina los espacios en blanco al inicio y al final de la cadena de texto.
LLM_Provider = Literal["openai", "anthropic", "mock"]

class ChatMessage(BaseModel):
    role: Literal[
        "system",
        "user",
        "assistant",
    ]
    content: NonEmptyStr

class GenerationParams(BaseModel):
    max_tokens: int = Field(default=1024, gt=0)
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)
#default = valor es un valor asignado si el usuario no lo asigna
#ge : Mayor o igual que [Numero que se le indique]
#le : Menor o igual que [Numero que se le indique]
#gt : Pedir que sea mayor que [Numero que se le indique] Para ese caso seria 
#que el maximo de tokens sea mayor a 0

class ModelResponse(BaseModel): #ESTRUCTURA SIMILAR PARA TODOS LOS PROVEEDORES DE MODELOS
    model: str
    provider: LLM_Provider
    content: str




