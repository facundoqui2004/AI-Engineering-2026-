# Ejercicio: Orquestador concurrente de modelos
# En este ejercicio, simularás la lógica de un backend que debe consultar múltiples fuentes de IA de forma eficiente.

# Pasos:

# Configuración Inicial: Crea un entorno con Python 3.12+.
# Simulación de Llamadas: Define tres corrutinas async def que simulen llamadas a diferentes modelos (por ejemplo,
#  gpt_4_call, claude_3_call, local_llama_call)
# . Cada una debe usar await asyncio.sleep() con diferentes tiempos de espera para simular latencia de red.
# Orquestación: Implementa una función principal que dispare las tres llamadas simultáneamente usando asyncio.gather.
# Resiliencia: Añade un asyncio.timeout de 2 segundos a la ejecución total. Si alguna llamada tarda más, el programa debe capturar la excepción y mostrar un mensaje de error sin detenerse.
# Control de Flujo: Utiliza un asyncio.Semaphore para asegurar que, aunque intentes disparar 10 simulaciones de llamadas, solo 2 se ejecuten al mismo tiempo.
# Criterios de Aceptación:

# El código no debe usar time.sleep (bloqueante).
# Se debe observar en los logs que las tareas inician casi al mismo tiempo.
# Se debe manejar correctamente la excepción TimeoutError.
import asyncio
import random
import time

# PRIMERA CORRUTINA
async def gpt_4_call(text: str, sem: asyncio.Semaphore) -> dict:
    async with sem:
        print(f"Inicia gpt_4_call para {text}")
        latency = random.uniform(1.0, 2.5)
        await asyncio.sleep(latency)
        return {"text": text, "dim": 1536, "ok": True}



# SEGUNDA CORRUTINA
async def claude_3_call(text: str, sem: asyncio.Semaphore) -> dict:
    async with sem:
        print(f"Inicia claude_3_call para {text}")
        latency = random.uniform(1.3, 2.5) 
        await asyncio.sleep(latency)
        return {"text": text, "dim":1546, "ok": True}




# TERCERA CORRUTINA
async def local_llama_call(text: str, sem: asyncio.Semaphore) -> dict:
    async with sem:
        print(f"Inicia local_llama_call para {text}")
        latency = random.uniform(0.9, 2.5) 
        await asyncio.sleep(latency)
        return {"text": text, "dim":1576, "ok": True} 

# Funcion main
async def main():
    sem = asyncio.Semaphore(2)
    modelos = [gpt_4_call, claude_3_call, local_llama_call]
    inicio = time.perf_counter()

    tareas = [
        modelos[i % 3](f"documento_{i}", sem)
        for i in range(10)
    ]
    #Orquesto de las tareas concurrentes con un timeout de 2 segundos para toda la ejecución
    try:
        async with asyncio.timeout(2.0):
            resultados = await asyncio.gather(*tareas)
            ok = [r for r in resultados if isinstance(r, dict) and r.get("ok")]
            print(f"Procesados: OK {len(ok)}/{len(resultados)} en {time.perf_counter() - inicio:.2f}s")
    except TimeoutError:
        print(f"Error: la ejecución total superó los 2 segundos ({time.perf_counter() - inicio:.2f}s).")

if __name__ == "__main__":
    asyncio.run(main())