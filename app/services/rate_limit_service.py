import asyncio
import time
from typing import Optional, Callable, Any
import random
from app.core.logger import get_logger

logger = get_logger(__name__)

class RateLimiter:
    """Rate limiter para controlar requests a APIs externas."""
    
    def __init__(self, max_requests: int = 2, time_window: float = 1.0):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = []
        self.lock = asyncio.Lock()
    
    async def acquire(self):
        """Adquirir permiso para hacer un request respetando rate limits."""
        async with self.lock:
            now = time.time()
            
            # Remover requests antiguos fuera de la ventana de tiempo
            self.requests = [req_time for req_time in self.requests 
                           if now - req_time < self.time_window]
            
            # Si hemos alcanzado el límite, esperar
            if len(self.requests) >= self.max_requests:
                sleep_time = self.time_window - (now - self.requests[0]) + 0.1
                logger.info(f"Rate limit reached, sleeping for {sleep_time:.2f}s")
                await asyncio.sleep(sleep_time)
                return await self.acquire()  # Retry after sleep
            
            # Registrar este request
            self.requests.append(now)
            return True

class RetryManager:
    """Manager para reintentos con backoff exponencial."""
    
    @staticmethod
    async def retry_with_backoff(
        func: Callable,
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 10.0,
        backoff_factor: float = 2.0,
        jitter: bool = True
    ) -> Any:
        """
        Ejecutar función con reintentos y backoff exponencial.
        
        Args:
            func: Función async a ejecutar
            max_retries: Número máximo de reintentos
            base_delay: Delay inicial en segundos
            max_delay: Delay máximo en segundos
            backoff_factor: Factor de multiplicación para backoff
            jitter: Añadir jitter aleatorio para evitar thundering herd
        """
        last_exception = None
        
        for attempt in range(max_retries + 1):
            try:
                return await func()
            except Exception as e:
                last_exception = e
                
                # Si es el último intento, re-raise la excepción
                if attempt == max_retries:
                    logger.error(f"All {max_retries} retry attempts failed", error=str(e))
                    raise e
                
                # Calcular delay con backoff exponencial
                delay = min(base_delay * (backoff_factor ** attempt), max_delay)
                
                # Añadir jitter aleatorio
                if jitter:
                    delay += random.uniform(0, delay * 0.1)
                
                logger.warning(f"Attempt {attempt + 1} failed, retrying in {delay:.2f}s", 
                             error=str(e))
                await asyncio.sleep(delay)
        
        # Nunca debería llegar aquí, pero por seguridad
        raise last_exception

# Instancia global del rate limiter para GitHub Models
github_rate_limiter = RateLimiter(max_requests=1, time_window=1.0)  # Más conservador

async def with_rate_limit_and_retry(func: Callable, *args, **kwargs) -> Any:
    """
    Wrapper que combina rate limiting y retry logic.
    """
    async def wrapped_func():
        await github_rate_limiter.acquire()
        return await func(*args, **kwargs)
    
    return await RetryManager.retry_with_backoff(
        wrapped_func,
        max_retries=3,
        base_delay=1.0,
        max_delay=5.0
    )
