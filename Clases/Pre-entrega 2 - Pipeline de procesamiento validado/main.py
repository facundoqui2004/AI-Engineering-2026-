import asyncio
from src.chains.pipeline import crear_cadena_prompt
async def main() -> None:
    cadena = crear_cadena_prompt()
    resultado = await cadena.ainvoke({"tema": "Inteligencia Artificial"})

    print(f"Resultado del prompt: {resultado.tecnologias}")
    print(f"Dificultad: {resultado.nivel_de_criticidad}")
    print(f"\nResumen:\n{resultado.resumen}")
    print(f"\nPuntos Clave:")

    for punto in resultado.puntos_clave:
        print(f"- {punto}")

    print(f"\nEjemplo prácticos:\n{resultado.ejemplo_practico}")



if __name__ == "__main__":
    asyncio.run(main())