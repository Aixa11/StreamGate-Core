# StreamGate Core (High-Availability Streaming Access System)
## Python Backend Engineering - Enterprise Scale 

---

## 1. Vision General del Sistema

`stream_gate_core` es un middleware perimetral de alta disponibilidad diseñado para gestionar picos masivos de tráfico. A diferencia de las implementaciones estándar, este sistema utiliza una **arquitectura basada en eventos** desacoplada mediante **Redis**, permitiendo procesar flujos de datos en tiempo real con una infraestructura escalable.

---

## 2. Diagrama del Flujo Pipeline

El sistema opera bajo un patrón *Producer-Consumer*, donde el tráfico es inyectado en un bus de mensajería para garantizar resiliencia y escalabilidad:



```
 [ Tráfico Real ] (Productor: producer.py)
         │
         ▼
 ┌──────────────────────────────────────────────┐
 │ BUS DE MENSAJES (Redis Pub/Sub - Docker)     │ ──► Sistema desacoplado y 
 │ (disney_redis_bus)                           │     persistente en tiempo real.
 └──────────────────────────────────────────────┘
         │
         ▼ (Consumidor: main.py)
 ┌──────────────────────────────────────────────┐
 │ 1. FILTRO DE ENTRADA ASÍNCRONAL (Asyncio)    │ ──► Absorbe conexiones de red
 │    - Rate Limiting verificado via Redis      │     con latencia mínima.
 └──────────────────────────────────────────────┘
         │
         ▼
 ┌──────────────────────────────────────────────┐
 │ 2. PROCESAMIENTO CPU-INTENSIVO (Multiproces) │ ──► Firmado DRM distribuido fuera
 │    - Bypass del GIL con ProcessPoolExecutor  │     del bucle de eventos principal.
 └──────────────────────────────────────────────┘
         │
         ▼
 ┌──────────────────────────────────────────────┐
 │ 3. GOBERNANZA Y PRIORIZACIÓN (Core Engine)   │ ──► Lógica de Tiers (Premium/Std)
 │    - LRU Cache + Cola de Prioridad (heapq)   │     y desalojo TTL inteligente.
 └──────────────────────────────────────────────┘
```
---

## 3. Criterio de Ingenieria y Filosofia de Diseño (Arquitectura 2026)

Más allá de la implementación técnica de librerías, este proyecto fue estructurado bajo tres pilares de intelecto arquitectónico y sentido de negocio:

### 🧠 Dominio Avanzado de Concurrencia y el Factor GIL
* **El Enfoque:** En sistemas distribuidos de streaming, las tareas tienen naturalezas radicalmente distintas. `Asyncio` por sí solo no paraleliza cálculos matemáticos debido al *Global Interpreter Lock (GIL)* de Python.
* **La Solución:** Se diseñó un modelo de concurrencia híbrido. Se utiliza **I/O Asíncrono (`asyncio`)** para absorber de forma eficiente y sin bloqueo miles de conexiones de red rápidas (como la verificación de ventanas de tiempo en el *Rate Limiter*). En paralelo, se implementa un **`ProcessPoolExecutor` (`multiprocessing`)** para delegar las tareas pesadas de CPU (como el firmado criptográfico de tokens DRM de video) a procesos hijos independientes, logrando un uso real de todos los núcleos físicos de la infraestructura Cloud.

### 🎯 Algoritmos Practicos con Sentido de Negocio (LeetCode Eficiente)
* **El Enfoque:** Ante una saturación de accesos perimetrales, las estructuras abstractas complejas añaden sobrecarga innecesaria. El negocio de streaming requiere priorizar flujos de monetización garantizando equidad.
* **La Solución:** Se implementó una **Cola de Prioridad Resiliente** utilizando el módulo nativo `heapq` estructurado bajo reglas de negocio estrictas por niveles de suscripción (*Premium, Standard, Free*). Para resolver el problema de *Starvation* (evitar que los usuarios de niveles inferiores queden bloqueados indefinidamente), la estructura evalúa una tupla que integra un índice secuencial incremental. Esto garantiza un comportamiento **FIFO (First In, First Out)** estricto dentro de una misma categoría de prioridad, balanceando la experiencia de usuario con el ROI de la plataforma.

### 🔒 Gobernanza de Datos y Optimizacion de Memoria
* **El Enfoque:** Las consultas repetitivas a bases de datos relacionales destruyen el rendimiento en eventos en vivo. El almacenamiento en caché perimetral debe ser autolimpiable para evitar la persistencia de payloads obsoletos o corruptos.
* **La Solución:** Se modeló conceptualmente un **Caché LRU (Least Recently Used)** dinámico utilizando `OrderedDict`. El sistema inyecta una estrategia de Gobernanza de Datos validando marcas de tiempo (*Time-To-Live / TTL*) directamente en la operación de lectura. Esto emula la lógica de optimización de memoria de clústeres distribuidos como *Redis*, asegurando que los datos inválidos sean desalojados inmediatamente y blindando la integridad de las sesiones de streaming activas.

---

## 4. Estructura del Repositorio

```
stream_gate_core/
├── core_engine/
│   ├── __init__.py
│   ├── lru_cache.py            # Optimizacion de memoria y TTL (Gobernanza)
│   ├── concurrency_manager.py  # Manejo hibrido Asyncio + Multiprocessing (GIL)
│   └── priority_queue.py       # Algoritmo de colas con reglas de negocio (heapq)
├── system_design/
│   └── README.md               # Analisis e infraestructura Cloud (AWS/OCI)
├── tests/                      # Suite de QA (pytest-asyncio)
├── requirements.txt            # Dependencias del proyecto
├── main.py               # Consumidor de eventos (Redis Subscriber)
├── producer.py           # Inyector de tráfico real (Event Producer)
└── docker-compose.yml    # Orquestación de infraestructura (Redis Stack)
```

---

## 5. El Impacto en el Negocio:

Para entender el valor intelectual de este diseño sin entrar en tecnicismos de código, imagemos que el sistema es la entrada a un complejo de cines gigante (Disney+/ESPN) durante el estreno de la película más esperada del año:

* La Recepción de la Entrada (Manejo de Concurrencia): En lugar de tener una sola fila lenta donde una sola persona revisa los bolsos y vende los tickets, pusimos un equipo ultra rápido en la puerta que solo mira los boletos a toda velocidad. Si alguien intenta meterse a la fuerza de forma sospechosa repetidas veces, se le frena en seco de inmediato (nuestro Rate Limiter asíncrono).

* La Oficina de Seguridad (Bypass del GIL con Procesos): Validar la autenticidad de un ticket VIP de alta seguridad requiere llamar al gerente y verificar firmas en la oficina central, lo cual toma tiempo. Si hiciéramos esto en la misma puerta, la fila no avanzaría. Por eso, derivamos esa tarea pesada a múltiples ventanillas de atención independientes corriendo al mismo tiempo (nuestro procesamiento en paralelo).

* El Mostrador Autolimpiable (Caché y Gobernanza): Para no ir hasta el depósito principal cada vez que un cliente pide un balde de pochoclos, los empleados tienen un mostrador térmico pequeño al alcance de la mano. Sin embargo, si un producto pasa demasiado tiempo ahí o se enfría, se descarta inmediatamente en lugar de entregarlo vencido, manteniendo el mostrador siempre con comida fresca y limpia (nuestra validación de memoria y TTL).

* La Fila de Espera Justa (Cola de Prioridades sin Bloqueos): Si la sala de cine se llena, la gente debe esperar afuera. Para cuidar el negocio, hacemos pasar primero a quienes pagaron la membresía Premium, luego a la Standard, y al final a los accesos gratuitos. Pero para ser intelectualmente justos y evitar que los usuarios de nivel bajo se queden a vivir en la calle y se enojen con la marca, respetamos estrictamente el orden de llegada de cada grupo. El primero que llegó de los gratis pasará apenas haya un lugar disponible, garantizando equidad operativa.

* La Ventaja del Bus de Datos: Al usar Redis, el sistema es como un **aeropuerto**. Si llega un avión (ráfaga de tráfico), este no golpea directamente al personal de tierra (procesador), sino que espera en una "pista" (Redis) hasta que el equipo de procesamiento tiene capacidad para atenderlo. Esto garantiza que ningún dato se pierda, incluso si el volumen de usuarios supera momentáneamente nuestra capacidad de procesamiento.

---

## 6. Guias de Ejecucion y Testing Profesional

Requisitos Previos
Python 3.10 o superior instalado.

Para correr este ecosistema, utilizaremos contenedores para la infraestructura y scripts asíncronos para el flujo de datos, siga estos pasos secuenciales:

1. Inicializar el Entorno Virtual Local
Active su entorno virtual según su sistema operativo para aislar las dependencias del core:
```
python -m venv venv
source venv/Scripts/activate  # En Windows (Git Bash)
# o en PowerShell: .\venv\Scripts\Activate.ps1
```
2. Instalar el Stack de Alta Disponibilidad y Pruebas
Instale las dependencias del motor junto con las herramientas necesarias para la simulación y recolección de pruebas asíncronas:
```
pip install -r requirements.txt
# Instalar el plugin necesario para interceptar corrutinas asíncronas:
pip install pytest-asyncio
```
3. Levantar la Infraestructura (Redis Stack)
Utilizamos Docker para asegurar un entorno idéntico al de producción.
```
docker-compose up -d
```
4. Ejecutar la Simulacion 
Lance el orquestador perimetral principal para visualizar el comportamiento de la hibridación de la concurrencia en la consola:
```
python main.py
```
5. Inyectar Tráfico Real
En una terminal separada, ejecute el productor que genera eventos en tiempo real hacia Redis:
```
python producer.py
```
6. Monitoreo en Tiempo Real
Puede inspeccionar el bus de datos en vivo ejecutando:
```
docker exec -it disney_redis_bus redis-cli monitor
```
7. Validaciones (QA)
Ejecute la suite de pruebas para asegurar la integridad de los algoritmos:
```
python -m pytest -v
```
Al ejecutar el framework de pruebas, la suite de control de calidad orquestará un entorno de ejecución asíncrono para validar tres puntos críticos de integridad operativa:

* test_lru_cache_eviction (PASSED): Valida la lógica de desalojo del caché LRU mediante OrderedDict, asegurando la integridad de la memoria bajo condiciones de alta concurrencia.
* test_priority_queue_fifo (PASSED): Verifica el algoritmo de colas de prioridad (Tiers: Premium/Standard/Free), garantizando un ordenamiento FIFO estricto dentro de cada nivel para evitar el fenómeno de Starvation.
* test_rate_limiter_blocking (PASSED): Valida, mediante pytest-asyncio, la gestión de corrutinas en el gestor de tráfico. Confirma que el sistema aplica correctamente la política de Rate Limiting, bloqueando el tráfico excedente en tiempo real sin degradar la capacidad de cómputo del sistema.