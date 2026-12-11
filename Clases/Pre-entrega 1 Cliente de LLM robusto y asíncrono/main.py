import argparse
import asyncio
import anthropic
import openai
from pydantic import ValidationError
from fabrica import crear_cliente, generar_con_reintentos
from schema import ChatMessage, GenerationParams, LLM_Provider


async def preguntar_con_limite(
    proveedor: LLM_Provider,
    messages: list[ChatMessage],
    params: GenerationParams,
) -> str:
    try:
        cliente = crear_cliente(proveedor)
    except ValueError as error:
        return f"{proveedor}: error de configuración ({error})"

    try:
        async with asyncio.timeout(20):
            respuesta = await generar_con_reintentos(cliente, messages, params)
            if respuesta is None:
                return f"{proveedor}: no se obtuvo respuesta"
            return f"-------{proveedor.upper()}: -------- \n {respuesta.content}"
    except ValueError as error:
        return f"{proveedor}: error de validación ({error})"
    except TimeoutError:
        return f"{proveedor} tardó demasiado"


async def comparar_modelos(
    messages: list[ChatMessage],
    params: GenerationParams,
) -> None:
    resultados = await asyncio.gather(
        preguntar_con_limite("openai", messages, params),
        preguntar_con_limite("anthropic", messages, params),
        preguntar_con_limite("mock", messages, params),
    )
    for r in resultados:
        print(f"\n{r}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Cliente LLM asíncrono")
    parser.add_argument(
        "--comparar",
        action="store_true",
        help="Compara openai, anthropic y mock en paralelo",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="Temperatura de generación (entre 0 y 2)",
    )
    return parser.parse_args()


async def main() -> None:
    args = parse_args()

    try:
        params = GenerationParams(temperature=args.temperature)
    except ValidationError as error:
        print(f"Error de validación en parámetros: {error}")
        return

    messages = [
        ChatMessage(role="system", content="Responde en español de forma clara y breve."),
        ChatMessage(role="user", content="¿Qué es la entropía?"),
    ]

    if args.comparar:
        await comparar_modelos(messages, params)
        return

    try:
        client = crear_cliente()
    except ValueError as error:
        print(f"Error de configuración: {error}")
        return

    # 1. Generación con reintentos y manejo de errores
    try:
        response = await generar_con_reintentos(client, messages, params)
    except ValueError as error:
        print(f"Error de validación: {error}")
        return

    if response is None:
        return
    print(response.content)

    # 2. Streaming asíncrono con manejo de errores
    print("\n--- Streaming ---")
    try:
        async for chunk in client.stream(messages, params):
            print(chunk, end="", flush=True)
        print()
    except ValueError as error:
        print(f"\nError de validación en streaming: {error}")
    except (openai.AuthenticationError, anthropic.AuthenticationError):
        print("\nError de autenticación en streaming: revisa tu API key en .env.")
    except (openai.APIError, anthropic.APIError) as error:
        print(f"\nError de API en streaming: {error}")


if __name__ == "__main__":
    asyncio.run(main())