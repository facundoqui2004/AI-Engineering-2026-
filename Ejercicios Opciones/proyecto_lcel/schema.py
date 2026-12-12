from typing import Annotated, Literal
from pydantic import BaseModel, Field, StringConstraints

NomEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1), Field(description="Cadena de texto no vacía")]

LLM_Provider = Literal["openai", "anthropic"]

class ChatMessage(BaseModel):
    role: Literal["system",
                   "user",
                    "assistant"
                    ]
    content: NomEmptyStr

class GenerationParams(BaseModel):
    max_tokens: int = Field(default=1024, gt=0
    ,description="Número máximo de tokens a generar")
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)

class ModelResponse(BaseModel):
    model: str
    provider: LLM_Provider
    content: str
    