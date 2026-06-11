# -*- coding: utf-8 -*-
import redis
import json
import asyncio
import random
import time

async def produce_traffic():
    # Conexión al servidor local de Redis
    r = redis.Redis(host='localhost', port=6379, db=0)
    
    tiers = ["Premium", "Standard", "Free"]
    
    print("[PRODUCER] Iniciando inyección de tráfico masivo...")
    
    try:
        count = 0
        while True:
            # Simulamos un usuario nuevo cada vez (ráfagas aleatorias)
            user_data = {
                "user_id": f"USR_{random.randint(1000, 9999)}",
                "token_data": f"PAYLOAD_VIDEO_STREAM_{random.getrandbits(32):x}",
                "tier": random.choice(tiers),
                "timestamp": time.time()
            }
            
            # Publicamos el evento en el canal 'live_stream_traffic'
            r.publish('live_stream_traffic', json.dumps(user_data))
            
            count += 1
            if count % 10 == 0:
                print(f"[PRODUCER] Se han inyectado {count} peticiones en la cola...")
            
            # Simulamos tráfico en tiempo real (pequeña pausa aleatoria entre peticiones)
            await asyncio.sleep(random.uniform(0.01, 0.1))
            
    except KeyboardInterrupt:
        print("\n[PRODUCER] Tráfico detenido por el usuario.")

if __name__ == "__main__":
    asyncio.run(produce_traffic())