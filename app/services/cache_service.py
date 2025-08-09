import hashlib
from typing import Dict, Any, Optional
import time
import json
from app.core.logger import get_logger

logger = get_logger(__name__)

class LLMCacheService:
    """Servicio de caché global para respuestas de LLM."""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(LLMCacheService, cls).__new__(cls)
            cls._instance._init_cache()
        return cls._instance
    
    def _init_cache(self):
        """Inicializar el cache interno."""
        self.cache = {}
        self.ttl = 3600  # 1 hora
        self.pattern_cache = {}
        self.hits = 0
        self.misses = 0
        logger.info("🚀 Cache LLM inicializado")
    
    def get(self, key: str) -> Optional[str]:
        """Obtener valor del cache si existe y no expiró."""
        if key not in self.cache:
            self.misses += 1
            return None
        
        value, timestamp = self.cache[key]
        if time.time() - timestamp > self.ttl:
            # Expiró pero mantener en cache con menor TTL
            del self.cache[key]
            self.misses += 1
            return None
            
        self.hits += 1
        logger.info(f"✅ Cache HIT - {key[:10]}... (hits: {self.hits}, misses: {self.misses})")
        return value
    
    def set(self, key: str, value: str) -> None:
        """Guardar valor en cache con timestamp."""
        self.cache[key] = (value, time.time())
        logger.info(f"📝 Cache SET - {key[:10]}...")
    
    def get_hash_key(self, prompt: str) -> str:
        """Generar hash único para prompt."""
        return hashlib.md5(prompt.encode('utf-8')).hexdigest()
    
    def get_pattern_key(self, data: Dict[str, Any]) -> str:
        """Generar key por patrones de datos."""
        # Extraer datos clave sin valores exactos
        pattern = {
            "industry": data.get("industry", ""),
            "revenue_tier": self._categorize_value(data.get("revenue", 0), [10000, 50000, 200000, 1000000]),
            "years_tier": self._categorize_value(data.get("years_in_business", 0), [2, 5, 10]),
            "risk_profile": self._quick_risk_profile(data)
        }
        return f"pattern_{hashlib.md5(json.dumps(pattern).encode()).hexdigest()}"
    
    def _categorize_value(self, value: float, tiers: list) -> int:
        """Categorizar valor numérico en tiers."""
        for i, tier in enumerate(tiers):
            if value < tier:
                return i
        return len(tiers)
    
    def _quick_risk_profile(self, data: Dict[str, Any]) -> str:
        """Perfil de riesgo rápido basado en ratios básicos."""
        try:
            revenue = data.get("revenue", 0)
            expenses = data.get("expenses", 0)
            assets = data.get("assets", 0)
            liabilities = data.get("liabilities", 0)
            
            if revenue == 0 or assets == 0:
                return "unknown"
                
            profit_margin = (revenue - expenses) / revenue if revenue > 0 else -1
            debt_ratio = liabilities / assets if assets > 0 else 2
            
            if profit_margin > 0.2 and debt_ratio < 0.5:
                return "low_risk"
            elif profit_margin > 0 and debt_ratio < 0.8:
                return "medium_risk"
            else:
                return "high_risk"
        except:
            return "unknown"
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas del cache."""
        total = self.hits + self.misses
        hit_rate = (self.hits / total) * 100 if total > 0 else 0
        return {
            "hits": self.hits,
            "misses": self.misses,
            "total": total,
            "hit_rate": round(hit_rate, 2),
            "cache_size": len(self.cache),
            "pattern_cache_size": len(self.pattern_cache)
        }
    
    def clear_cache(self) -> None:
        """Limpiar todo el cache."""
        self.cache.clear()
        self.pattern_cache.clear()
        logger.info("🧹 Cache limpiado")
    
    def cleanup_expired(self) -> int:
        """Limpiar entradas expiradas del cache."""
        current_time = time.time()
        expired_keys = []
        
        for key, (value, timestamp) in self.cache.items():
            if current_time - timestamp > self.ttl:
                expired_keys.append(key)
        
        for key in expired_keys:
            del self.cache[key]
        
        logger.info(f"🧹 Limpiadas {len(expired_keys)} entradas expiradas del cache")
        return len(expired_keys)

# Instancia global
llm_cache = LLMCacheService()
