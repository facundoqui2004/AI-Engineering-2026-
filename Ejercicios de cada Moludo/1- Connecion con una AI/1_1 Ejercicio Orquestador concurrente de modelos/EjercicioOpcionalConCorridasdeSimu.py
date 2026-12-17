import asyncio
import random
import time

async def gpt_4_call(text: str, sem: asyncio.Semaphore, inicio: float, verbose: bool = False) -> dict:
    async with sem:
        t_inicio = time.perf_counter() - inicio
        if verbose:
            print(f"[{t_inicio:05.2f}s] Inicia gpt_4_call para {text}")
        latency = random.uniform(0.25, 0.45)
        await asyncio.sleep(latency)
        t_fin = time.perf_counter() - inicio
        if verbose:
            print(f"[{t_fin:05.2f}s] Finaliza gpt_4_call para {text} ({latency:.2f}s)")
        return {"modelo": "gpt-4", "text": text, "latencia": round(latency, 2), "ok": True}


async def claude_3_call(text: str, sem: asyncio.Semaphore, inicio: float, verbose: bool = False) -> dict:
    async with sem:
        t_inicio = time.perf_counter() - inicio
        if verbose:
            print(f"[{t_inicio:05.2f}s] Inicia claude_3_call para {text}")
        latency = random.uniform(0.30, 0.55)
        await asyncio.sleep(latency)
        t_fin = time.perf_counter() - inicio
        if verbose:
            print(f"[{t_fin:05.2f}s] Finaliza claude_3_call para {text} ({latency:.2f}s)")
        return {"modelo": "claude-3", "text": text, "latencia": round(latency, 2), "ok": True}


async def local_llama_call(text: str, sem: asyncio.Semaphore, inicio: float, verbose: bool = False) -> dict:
    async with sem:
        t_inicio = time.perf_counter() - inicio
        if verbose:
            print(f"[{t_inicio:05.2f}s] Inicia local_llama_call para {text}")
        latency = random.uniform(0.15, 0.35)
        await asyncio.sleep(latency)
        t_fin = time.perf_counter() - inicio
        if verbose:
            print(f"[{t_fin:05.2f}s] Finaliza local_llama_call para {text} ({latency:.2f}s)")
        return {"modelo": "local-llama", "text": text, "latencia": round(latency, 2), "ok": True}


# 2. Una corrida completa de simulación
async def correr_simulacion(timeout_s: float = 2.0, verbose: bool = False) -> dict:
    sem = asyncio.Semaphore(2)
    modelos = [gpt_4_call, claude_3_call, local_llama_call]
    inicio = time.perf_counter()

    tareas = [
        modelos[i % 3](f"documento_{i}", sem, inicio, verbose)
        for i in range(10)
    ]

    try:
        async with asyncio.timeout(timeout_s):
            resultados = await asyncio.gather(*tareas)
            ok = [r for r in resultados if isinstance(r, dict) and r.get("ok")]
            return {
                "exito": True,
                "procesados": len(ok),
                "total": len(resultados),
                "tiempo": time.perf_counter() - inicio,
            }
    except TimeoutError:
        return {
            "exito": False,
            "procesados": 0,
            "total": len(tareas),
            "tiempo": time.perf_counter() - inicio,
        }


# 3. Ejecución de N corridas y comparación
async def main():
    num_corridas = 10
    timeout_s = 2.0
    verbose = False  # Cambiá a True si querés ver el detalle de cada tarea

    resultados = []
    for i in range(1, num_corridas + 1):
        res = await correr_simulacion(timeout_s=timeout_s, verbose=verbose)
        resultados.append(res)
        estado = "ÉXITO" if res["exito"] else "TIMEOUT"
        print(f"Corrida {i:02d}: {estado:<7} | OK {res['procesados']:02d}/{res['total']} | {res['tiempo']:.2f}s")

    exitos = [r for r in resultados if r["exito"]]
    fallos = [r for r in resultados if not r["exito"]]
    tasa_exito = (len(exitos) / num_corridas) * 100

    print("\n--- Resumen de la simulación ---")
    print(f"Corridas totales : {num_corridas} (timeout={timeout_s}s)")
    print(f"Éxitos           : {len(exitos)} ({tasa_exito:.1f}%)")
    print(f"Timeouts         : {len(fallos)} ({100 - tasa_exito:.1f}%)")
    if exitos:
        tiempos_ok = [r["tiempo"] for r in exitos]
        print(f"Tiempo prom. OK  : {sum(tiempos_ok) / len(tiempos_ok):.2f}s (mín {min(tiempos_ok):.2f}s / máx {max(tiempos_ok):.2f}s)")

    print("\nEl orquestador finalizó de forma controlada sin detenerse por el error.")


if __name__ == "__main__":
    asyncio.run(main())