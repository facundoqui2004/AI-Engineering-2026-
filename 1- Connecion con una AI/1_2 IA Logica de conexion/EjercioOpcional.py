import asyncio
import random
import time

# 1. Simulación de llamadas a modelos (latencias ajustadas para convivir con timeout de 2s)
async def gpt_4_call(text: str, sem: asyncio.Semaphore, inicio: float) -> dict:
    async with sem:
        t_inicio = time.perf_counter() - inicio
        print(f"[{t_inicio:05.2f}s] Inicia gpt_4_call para {text}")
        latency = random.uniform(0.25, 0.45)
        await asyncio.sleep(latency)
        t_fin = time.perf_counter() - inicio
        print(f"[{t_fin:05.2f}s] Finaliza gpt_4_call para {text} ({latency:.2f}s)")
        return {"modelo": "gpt-4", "text": text, "latencia": round(latency, 2), "ok": True}

async def claude_3_call(text: str, sem: asyncio.Semaphore, inicio: float) -> dict:
    async with sem:
        t_inicio = time.perf_counter() - inicio
        print(f"[{t_inicio:05.2f}s] Inicia claude_3_call para {text}")
        latency = random.uniform(0.30, 0.55)
        await asyncio.sleep(latency)
        t_fin = time.perf_counter() - inicio
        print(f"[{t_fin:05.2f}s] Finaliza claude_3_call para {text} ({latency:.2f}s)")
        return {"modelo": "claude-3", "text": text, "latencia": round(latency, 2), "ok": True}

async def local_llama_call(text: str, sem: asyncio.Semaphore, inicio: float) -> dict:
    async with sem:
        t_inicio = time.perf_counter() - inicio
        print(f"[{t_inicio:05.2f}s] Inicia local_llama_call para {text}")
        latency = random.uniform(0.15, 0.35)
        await asyncio.sleep(latency)
        t_fin = time.perf_counter() - inicio
        print(f"[{t_fin:05.2f}s] Finaliza local_llama_call para {text} ({latency:.2f}s)")
        return {"modelo": "local-llama", "text": text, "latencia": round(latency, 2), "ok": True}

# 2. Orquestación, resiliencia y control de flujo
async def main():
    sem = asyncio.Semaphore(2)
    modelos = [gpt_4_call, claude_3_call, local_llama_call]
    inicio = time.perf_counter()

    tareas = [
        modelos[i % 3](f"documento_{i}", sem, inicio)
        for i in range(10)
    ]

    try:
        async with asyncio.timeout(2.0):
            resultados = await asyncio.gather(*tareas)
            ok = [r for r in resultados if isinstance(r, dict) and r.get("ok")]
            print(f"[{time.perf_counter() - inicio:05.2f}s] Procesados: OK {len(ok)}/{len(resultados)}")
    except TimeoutError:
        print(f"[{time.perf_counter() - inicio:05.2f}s] Error: la ejecución total superó los 2 segundos.")

    print("El orquestador finalizó de forma controlada sin detenerse por el error.")

if __name__ == "__main__":
    asyncio.run(main())