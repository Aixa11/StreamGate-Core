# -*- coding: utf-8 -*-
import asyncio
import multiprocessing
import time
import math
from concurrent.futures import ProcessPoolExecutor

def compute_crypto_signature(payload: str) -> str:
    """
    Tarea pesada de CPU (CPU-Bound): Simula el firmado criptografico o descifrado 
    de tokens de seguridad DRM para tokens de Disney+/ESPN.
    Bypassea el GIL de Python usando procesos separados.
    """
    x = 0.0001
    for i in range(1, 500000):
        x += math.sqrt(i) * math.sin(i)
    return f"DRM_SIGNED_{hash(payload) & 0xffffffff:x}"

class DistributedTrafficManager:
    """
    Manejador hibrido de trafico. Utiliza Asyncio para operaciones I/O Bound (llamadas de red/APIs)
    y Multiprocessing para tareas CPU-Bound, optimizando la arquitectura bajo el GIL.
    """
    def __init__(self):
        self.rate_limits = {}

    async def check_rate_limit_io(self, user_id: str) -> bool:
        """
        Operacion I/O Bound: Simula la verificacion asincrona de limites (Rate Limiting)
        contra una instancia distribuida como Redis.
        """
        await asyncio.sleep(0.01)  # Simula latencia de red asincrona
        current_time = int(time.time())
        window = current_time - (current_time % 10) # Ventanas de 10 segundos
        
        key = f"{user_id}:{window}"
        count = self.rate_limits.get(key, 0)
        
        if count >= 5: # Limite: 5 peticiones por ventana de 10 segundos
            return False
            
        self.rate_limits[key] = count + 1
        return True

    async def process_batch_access(self, access_requests: list) -> list:
        """
        Procesa rafagas consecutivas coordinando I/O asincrono y paralelismo real en CPU.
        """
        start_time = time.time()
        print(f"[TRAFFIC] Procesando batch de {len(access_requests)} peticiones de acceso...")

        # Fase 1: Validacion de Rate Limits en paralelo asincrono (I/O Bound)
        io_tasks = [self.check_rate_limit_io(req['user_id']) for req in access_requests]
        rate_results = await asyncio.gather(*io_tasks)

        # Filtrar payloads validos omitiendo los denegados por Rate Limiter
        valid_payloads = [
            access_requests[i]['token_data'] 
            for i in range(len(access_requests)) if rate_results[i]
        ]
        
        denied_count = len(access_requests) - len(valid_payloads)
        if denied_count:
            print(f"[RATE LIMIT] Se denego el acceso a {denied_count} peticiones excesivas.")

        # Fase 2: Firmado de tokens DRM (CPU Bound) liberando el GIL mediante ProcessPoolExecutor
        loop = asyncio.get_running_loop()
        signed_tokens = []
        
        if valid_payloads:
            with ProcessPoolExecutor(max_workers=multiprocessing.cpu_count()) as executor:
                cpu_tasks = [
                    loop.run_in_executor(executor, compute_crypto_signature, payload)
                    for payload in valid_payloads
                ]
                signed_tokens = await asyncio.gather(*cpu_tasks)

        print(f"[TRAFFIC] Batch finalizado en {time.time() - start_time:.4f} segundos.")
        return signed_tokens