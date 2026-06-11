# -*- coding: utf-8 -*-
import pytest
import asyncio
from core_engine.lru_cache import GlobalSessionCache
from core_engine.priority_queue import LiveEventQueue
from core_engine.concurrency_manager import DistributedTrafficManager

# 1. TEST UNITARIO: Validar desalojo estricto del LRU Cache (Control de Memoria)
def test_lru_cache_eviction():
    """Valida que el cache elimine el elemento mas antiguo cuando supera la capacidad."""
    cache = GlobalSessionCache(capacity=2)
    
    cache.set_session("USER_1", {"stream": "ESPN_1"})
    cache.set_session("USER_2", {"stream": "Disney_Plus_1"})
    
    # Al agregar el tercero, USER_1 debe ser desalojado por el algoritmo LRU
    cache.set_session("USER_3", {"stream": "Star_Wars"})
    
    assert cache.get_session("USER_1") is None
    assert cache.get_session("USER_2") is not None
    assert cache.get_session("USER_3") is not None

# 2. TEST UNITARIO: Validar consistencia de prioridad FIFO (Sentido de Negocio)
def test_priority_queue_fifo():
    """Valida que los usuarios Premium pasen primero, respetando el orden de llegada."""
    queue = LiveEventQueue()
    
    queue.push_user("Free_User_1", "Free")
    queue.push_user("Premium_User_First", "Premium")
    queue.push_user("Premium_User_Second", "Premium")
    queue.push_user("Standard_User_1", "Standard")
    
    # El orden de salida estricto debe priorizar Tiers y luego orden de llegada (FIFO)
    assert queue.pop_next_user() == "Premium_User_First"
    assert queue.pop_next_user() == "Premium_User_Second"
    assert queue.pop_next_user() == "Standard_User_1"
    assert queue.pop_next_user() == "Free_User_1"

# 3. TEST ASÍNCRONO: Validar el bloqueo por Rate Limiting (Alta Disponibilidad)
@pytest.mark.asyncio
async def test_rate_limiter_blocking():
    """Valida que el gestor de trafico asincrono bloquee solicitudes que excedan la tasa."""
    traffic_manager = DistributedTrafficManager()
    
    # Simulamos que un mismo usuario envía 7 peticiones consecutivas en el mismo segundo
    mock_requests = [{"user_id": "SPAM_USER", "token_data": f"TOKEN_{i}"} for i in range(7)]
    
    signed_tokens = await traffic_manager.process_batch_access(mock_requests)
    
    # El limite configurado es 5 por ventana. Deben haberse generado exactamente 5 tokens.
    # Las ultimas 2 peticiones debieron ser rechazadas.
    assert len(signed_tokens) == 5