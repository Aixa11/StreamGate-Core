# -*- coding: utf-8 -*-
from collections import OrderedDict
import time

class GlobalSessionCache:
    """
    Implementacion conceptual de un LRU (Least Recently Used) Cache optimizado.
    Simula el almacenamiento de sesiones de streaming activas (Disney+/ESPN) en memoria
    para evitar golpear la base de datos relacional principal en picos de alta demanda.
    """
    def __init__(self, capacity: int, ttl_seconds: int = 300):
        self.cache = OrderedDict()
        self.capacity = capacity
        self.ttl = ttl_seconds

    def get_session(self, user_id: str) -> dict | None:
        if user_id not in self.cache:
            return None
        
        data, timestamp = self.cache[user_id]
        # Validar expiracion de sesion (Evitar datos corruptos / obsoletos)
        if time.time() - timestamp > self.ttl:
            self.cache.pop(user_id)
            return None
            
        # Mover al final para marcarlo como usado recientemente
        self.cache.move_to_end(user_id)
        return data

    def set_session(self, user_id: str, session_data: dict) -> None:
        if user_id in self.cache:
            self.cache.pop(user_id)
        elif len(self.cache) >= self.capacity:
            # Desalojar el elemento menos utilizado (el primero en OrderedDict)
            self.cache.popitem(last=False)
            
        self.cache[user_id] = (session_data, time.time())