# System Design: Global Streaming Scale Architecture (Disney+ / ESPN Equivalent)

Este modulo simula los componentes logicos necesarios para soportar eventos de millones de peticiones por segundo en la nube de AWS.

## Decisiones Criticas de Diseño e Infraestructura

1. **Estrategia de Caching Distribuido (Redis Sharding):**
   * El codigo en lru_cache.py simula la capa intermedia de memoria volatil. En produccion, se implementa mediante **Amazon ElastiCache para Redis** con Modo Cluster activo para distribuir las sesiones de tokens de reproduccion globales, reduciendo la latencia de lectura a <1ms.

2. **Manejo Estricto de Concurrencia (El Factor GIL):**
   * **Asyncio:** Utilizado en concurrency_manager.py para absorber picos masivos de conexiones I/O (llamadas HTTP / Handshakes de dispositivos moviles o Smart TVs) sin bloquear hilos del sistema operativo.
   * **Multiprocessing:** Delegacion del firmado criptografico DRM y parseo de payloads pesados a procesos hijos mediante un ProcessPoolExecutor, distribuyendo el calculo en todos los nucleos de la CPU de la instancia de AWS (ej. ECS/Fargate) evadiendo las restricciones del Global Interpreter Lock (GIL).

3. **Gobernanza y Tolerancia a Fallos:**
   * La cola de prioridad (priority_queue.py) mitiga los errores de "Thundering Herd" cuando colapsa un servidor perimetral de CDN, orquestando el reingreso ordenado basado en el Tier de monetizacion del cliente.
