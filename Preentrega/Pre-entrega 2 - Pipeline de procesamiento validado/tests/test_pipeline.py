"""Tests del pipeline: cadena LCEL, reintentos, async y validación.

Se corren con `python -m pytest -v` y usan solo modelos falsos (nunca gastan tokens).
"""

# asyncio: para correr la función async con asyncio.run() (como await en JS).
import asyncio
# logging: para capturar el log de error con caplog.
import logging

# RunnableLambda: convierte una función en un runnable para simular el modelo.
from langchain_core.runnables import RunnableLambda
import pytest
# ValidationError: error que tira Pydantic cuando un dato no cumple la regla.
from pydantic import ValidationError
from pipeline import crear_cadena_prompt, process_text
from config import settings
from models import RespuestaTecnica

# Respuesta válida de ejemplo para armar los datos de prueba.
RESPUESTA_VALIDA = {
    "tecnologias": ["Redis"],
    "nivel_de_criticidad": "alto",
    "resumen": "Redis no responde porque se llenó la memoria del servidor.",
    "puntos_clave": ["La memoria está llena", "El servicio quedó caído"],
    "ejemplo_practico": "Revisar maxmemory en redis.conf y borrar claves viejas.",
}


# 1) MODELO FALSO PARA PRUEBAS: simula respuestas buenas o malas, sin internet.
class ModeloFalsoPrueba:
    """Modelo de mentira: repite el comportamiento indicado en cada llamada."""

    def __init__(self, respuestas: list[str]):
        """Guarda la lista de respuestas y arranca el contador de llamadas en cero."""
        self.respuestas = respuestas  # "mal" o "bien" por llamada
        self.llamadas = 0  # cuenta cuántas veces se llamó al modelo

    def with_structured_output(self, schema, **kwargs):
        """Devuelve un runnable que arma el formulario (bien o mal) según la llamada."""
        def generar(_entrada):
            """Simula la respuesta del modelo: mala o buena según la cantidad de llamadas."""
            self.llamadas += 1
            # Si se acabaron las respuestas, repite la última (así "mal" falla siempre).
            comportamiento = self.respuestas[min(self.llamadas - 1, len(self.respuestas) - 1)]
            if comportamiento == "mal":
                # Criticidad inválida: Pydantic tira ValidationError, igual que con el modelo real.
                return schema(**{**RESPUESTA_VALIDA, "nivel_de_criticidad": "critico"})
            return schema(**RESPUESTA_VALIDA)

        return RunnableLambda(generar)


# 2) CASOS DE PRUEBA de SPEC.md §7 (uno por caso).
def test_modelo_falso_devuelve_analisis_valido(monkeypatch):
    """Caso 1: con el modo mock devuelve un análisis válido con al menos una tecnología."""
    # Forzamos el proveedor falso para no pedir keys ni llamar a internet.
    monkeypatch.setattr(settings, "llm_provider", "mock")

    resultado = asyncio.run(process_text("Redis no responde"))

    assert isinstance(resultado, RespuestaTecnica)
    assert len(resultado.tecnologias) >= 1


def test_reintenta_si_el_formulario_viene_mal():
    """Caso 2: si el modelo falla la 1ª vez y acierta la 2ª, reintenta y devuelve el resultado."""
    modelo = ModeloFalsoPrueba(["mal", "bien"])
    cadena = crear_cadena_prompt(modelo)

    resultado = asyncio.run(process_text("Redis no responde", cadena))

    assert isinstance(resultado, RespuestaTecnica)
    assert modelo.llamadas == 2


def test_siempre_mal_devuelve_none(caplog):
    """Caso 3: si el modelo responde siempre mal, devuelve None sin romper el programa."""
    modelo = ModeloFalsoPrueba(["mal"])
    cadena = crear_cadena_prompt(modelo)

    # caplog guarda los logs para poder revisar el de error.
    with caplog.at_level(logging.ERROR, logger="src.chains.pipeline"):
        resultado = asyncio.run(process_text("Redis no responde", cadena))

    assert resultado is None
    assert modelo.llamadas == 3  # probó los 3 intentos de .with_retry()
    assert "Error al analizar el texto" in caplog.text


def test_criticidad_invalida_da_validation_error():
    """Caso 4: un valor fuera de los permitidos en criticidad da ValidationError."""
    datos = {**RESPUESTA_VALIDA, "nivel_de_criticidad": "critico"}

    with pytest.raises(ValidationError):
        RespuestaTecnica(**datos)


def test_tecnologias_vacias_da_validation_error():
    """Caso 5: una lista de tecnologías vacía da ValidationError."""
    datos = {**RESPUESTA_VALIDA, "tecnologias": []}

    with pytest.raises(ValidationError):
        RespuestaTecnica(**datos)
