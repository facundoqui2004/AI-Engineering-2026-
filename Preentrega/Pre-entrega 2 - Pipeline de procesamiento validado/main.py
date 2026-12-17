"""Ejemplo de uso: analiza un log de ejemplo y muestra el JSON del resultado.

Es la punta del flujo: texto → prompt → modelo → RespuestaTecnica.
Se corre con `python main.py`.
"""

import asyncio
import logging

from chain import process_text


async def main() -> None:
    """Analiza un log de ejemplo y muestra el resultado como JSON legible."""
    # 1) LOGS: muestra en consola los logs de éxito y error (como console.log en JS).
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    # 2) ANÁLISIS: process_text atrapa los errores, loguea y devuelve None si algo falla.
    log_de_ejemplo = (
        "ERROR 2026-12-17 14:02:11 redis[1842]: "
        "OOM command not allowed when used memory > 'maxmemory'. Redis dejó de responder."
    )
    resultado = await process_text(log_de_ejemplo)

    # Si no se pudo analizar, ya quedó el log de error; se sale sin acceder a campos de None.
    if resultado is None:
        return

    # 3) SALIDA: model_dump_json convierte el formulario a JSON con sangría legible.
    print(resultado.model_dump_json(indent=2))


if __name__ == "__main__":
    # asyncio.run ejecuta la función async (como esperar una promesa en JS).
    asyncio.run(main())
