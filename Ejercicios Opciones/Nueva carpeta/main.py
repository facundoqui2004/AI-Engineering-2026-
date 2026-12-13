import asyncio
import os
from pathlib import Path
from typing import List, Optional
from pydantic import BaseModel, Field, ValidationError, field_validator
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env", override=True)

# TODO 1: Define la clase Pydantic 'EntityExtraction' 
# Debe tener: topic (str), entities (Lista de str), y sentiment_score (float entre 0 y 1)
class EntityExtraction(BaseModel):
    topic: str = Field(description="El tema principal o categoría general del texto analizado.")
    entities: list[str] = Field(description="Lista de entidades nombradas relevantes (personas, organizaciones, lugares, productos) mencionadas en el texto.")
    sentiment_score: float = Field(ge=0.0, le=1.0, description="Puntaje de sentimiento del texto en una escala de 0 (muy negativo) a 1 (muy positivo).")

    @field_validator("topic")
    @classmethod
    def topic_must_not_be_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("El campo 'topic' no puede estar vacío.")
        return cleaned

    @field_validator("entities")
    @classmethod
    def clean_entities(cls, values: list[str]) -> list[str]:
        return [item.strip() for item in values if item and item.strip()]

async def run_validated_chain(text: str):
    llm = ChatOpenAI(model="gpt-4o", temperature=0, api_key=os.getenv("OPENAI_API_KEY"))  # Reemplaza
    
    # TODO 2: Configura el modelo para usar la salida estructurada con Pydantic
    # Tip: Usa el método .with_structured_output()
    structured_llm = llm.with_structured_output(EntityExtraction) 
    
    # TODO 3: Agrega una estrategia de reintento con .with_retry() 
    # para que sea resiliente ante fallos de conexión (máximo 3 intentos).
    fallback_llm = RunnableLambda(
        lambda _: EntityExtraction(b 
            topic="desconocido",
            entities=[],
            sentiment_score=0.5,
        )
    )
    resilient_llm = structured_llm.with_retry(
        stop_after_attempt=3,
        wait_exponential_jitter=True,
    ).with_fallbacks([fallback_llm])
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Analiza el texto y extrae las entidades."),
        ("human", "{input}")
    ])
    
    # TODO 4: Une el prompt con el resilient_llm y ejecuta asíncronamente
    # No olvides manejar excepciones con try/except para capturar fallos de validación
    
    try:
        chain = prompt | resilient_llm
        resultado = await chain.ainvoke({"input": text})
        print(resultado.model_dump_json(indent=2))
    except ValidationError as e:
        print(f"Error de validación ({type(e).__name__}): {e}")
    except Exception as e:
        print(f"Fallo inesperado o de conexión ({type(e).__name__}): {e}")


if __name__ == "__main__":
    sample_text = "LangGraph es una extensión de LangChain para agentes cíclicos."
    asyncio.run(run_validated_chain(sample_text))
