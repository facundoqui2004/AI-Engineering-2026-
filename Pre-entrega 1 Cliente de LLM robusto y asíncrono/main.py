import asyncio
import os
from dotenv import load_dotenv
from schemas import ChatMessage
from clients import OpenAIClient, AnthropicClient


async def main():
    load_dotenv()

    client = AnthropicClient(api_key=os.getenv("ANTHROPIC_API_KEY"))

    messages = [
        ChatMessage(role="user", content="¿Que es una celula?"),
    ]

    print("-------Modo normal------")
    response = await client.generate(messages)
    print("Respuesta completa:")
    print(response.content)

    print("\n-------Modo streaming------")
    async for text in client.stream(messages):
        print(text, end="", flush=True)
    print("\nFin del streaming.")


if __name__ == "__main__":
    asyncio.run(main())