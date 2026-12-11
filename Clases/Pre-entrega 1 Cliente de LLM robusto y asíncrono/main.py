import asyncio
import anthropic
import openai

from fabrica import crear_cliente, generar_con_reintentos
from schema import ChatMessage, GenerationParams


async def main() -> None:
    try:
        client = crear_cliente()
    except ValueError as error:
        print(f"Error de configuración: {error}")
        return

    messages = [
        ChatMessage(role="system", content="Responde en español de forma clara y breve."),
        ChatMessage(role="user", content="¿Qué es la entropía?"),
    ]
    params = GenerationParams()

    # 1. Generación con reintentos y manejo de errores
    response = await generar_con_reintentos(client, messages, params)
    if response is None:
        return
    print(response.content)

    # 2. Streaming asíncrono con manejo de errores
    print("\n--- Streaming ---")
    try:
        async for chunk in client.stream(messages, params):
            print(chunk, end="", flush=True)
        print()
    except (openai.AuthenticationError, anthropic.AuthenticationError):
        print("\nError de autenticación en streaming: revisa tu API key en .env.")
    except (openai.APIError, anthropic.APIError) as error:
        print(f"\nError de API en streaming: {error}")


if __name__ == "__main__":
    asyncio.run(main())