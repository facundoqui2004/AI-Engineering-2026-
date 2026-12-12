import asyncio
from chains import build_chain

async def main():
    # Ejemplo 1: Usando el template de respuesta
    chain_respuesta = build_chain("respuesta")
    resultado = await chain_respuesta.ainvoke({
        "nivel": "Secundario",
        "pregunta": "¿Que es la entropía?",
    })
    print("Respuesta:\n", resultado)

    # Ejemplo 2: Usando el template de resumen
    chain_resumen = build_chain("resumen")
    resumen = await chain_resumen.ainvoke({
        "formato": "3 bullet points",
        "texto": resultado,
    })
    print("\nResumen:\n", resumen)

if __name__ == "__main__":
    asyncio.run(main())