# -*- coding: utf-8 -*-
import redis
import json
import asyncio
import sys
import os

# Asegurar que el sistema reconozca el directorio raíz
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core_engine.concurrency_manager import DistributedTrafficManager

async def consume_live_traffic():
    # Conexión al servidor Redis (levantado por Docker)
    try:
        r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
        pubsub = r.pubsub()
        pubsub.subscribe('live_stream_traffic')
    except Exception as e:
        print(f"[ERROR] No se pudo conectar a Redis: {e}")
        return

    traffic_manager = DistributedTrafficManager()
    print("[SYSTEM] Disney StreamGate Core - Consumidor Activo (Modo Tiempo Real)")
    print("[SYSTEM] Esperando trafico en el canal 'live_stream_traffic'...")

    # Bucle asíncrono para escuchar mensajes de Redis sin bloquear la CPU
    for message in pubsub.listen():
        if message['type'] == 'message':
            try:
                data = json.loads(message['data'])
                # Procesamos la peticion real en tiempo real
                result = await traffic_manager.process_batch_access([data])
                print(f"[PROCESS] User: {data['user_id']} | Tier: {data['tier']} | Status: Success")
            except Exception as e:
                print(f"[ERROR] Fallo en el procesamiento del payload: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(consume_live_traffic())
    except KeyboardInterrupt:
        print("\n[SYSTEM] Apagando StreamGate Core...")