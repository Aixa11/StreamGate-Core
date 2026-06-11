# -*- coding: utf-8 -*-
import heapq

class LiveEventQueue:
    """
    Logica de Negocio Practica:
    Maneja el encolamiento ordenado de usuarios intentando ingresar a un evento en vivo saturado (ESPN/Live Streams).
    Aplica prioridades dinamicas: Usuarios 'Premium' ingresan primero, seguidos por 'Standard',
    ordenados por marca de tiempo (FIFO dentro de la misma prioridad) para evitar Starvation.
    """
    def __init__(self):
        self._queue = []
        self._index = 0

    def push_user(self, user_id: str, tier: str):
        # Mapeo de prioridad inversa (Menor valor en heapq = Mayor prioridad)
        priority_map = {"Premium": 0, "Standard": 1, "Free": 2}
        priority = priority_map.get(tier, 3)
        
        # Guardamos la tupla (prioridad, indice_consecutivo, ID) para garantizar consistencia FIFO
        heapq.heappush(self._queue, (priority, self._index, user_id))
        self._index += 1

    def pop_next_user(self) -> str | None:
        if not self._queue:
            return None
        # Retorna el ID del usuario con mayor prioridad absoluta asignada
        return heapq.heappop(self._queue)[2]
        
    def size(self) -> int:
        return len(self._queue)