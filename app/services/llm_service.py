import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from typing import Dict, Any, Optional, List
import json
import random
from app.core.config import settings
from app.core.logger import get_logger
from app.services.cache_service import llm_cache
from app.services.rate_limit_service import with_rate_limit_and_retry

logger = get_logger(__name__)

class DemoLLM:
    """Demo LLM that provides realistic responses without API calls."""
    
    def __init__(self):
        self.model_name = "demo-gpt-4"
        self.temperature = 0.1
    
    def predict(self, text: str) -> str:
        """Generate demo responses based on input."""
        text_lower = text.lower()
        
        if "financial" in text_lower and "analysis" in text_lower:
            return self._financial_analysis_response()
        elif "reputation" in text_lower or "digital" in text_lower:
            return self._reputation_analysis_response()
        elif "risk" in text_lower and "score" in text_lower:
            return self._risk_scoring_response()
        elif "simulation" in text_lower:
            return self._simulation_response()
        elif "question" in text_lower or "?" in text:
            return self._qa_response(text)
        else:
            return self._general_response()
    
    async def apredict(self, text: str) -> str:
        """Async version of predict for compatibility."""
        return self.predict(text)
    
    async def ainvoke(self, messages) -> Any:
        """CrewAI compatibility method."""
        if isinstance(messages, list) and len(messages) > 0:
            content = getattr(messages[0], 'content', str(messages[0]))
        else:
            content = str(messages)
        
        class Response:
            def __init__(self, content):
                self.content = content
        
        return Response(await self.apredict(content))
    
    def _financial_analysis_response(self) -> str:
        return """Análisis Financiero Integral:

**Fortalezas Identificadas:**
- Flujo de caja positivo indica operaciones saludables
- Tendencia de crecimiento en ingresos muestra tracción en el mercado
- Ratio activos-pasivos demuestra estabilidad financiera

**Áreas de Atención:**
- Los gastos operativos podrían ser optimizados
- La gestión de capital de trabajo necesita atención
- La cobertura del servicio de deuda requiere monitoreo

**Recomendaciones:**
- Implementar pronósticos de flujo de caja
- Optimizar la eficiencia operacional
- Considerar opciones de reestructuración de deuda

**Score de Salud Financiera: 72/100**"""

    def _reputation_analysis_response(self) -> str:
        return """Análisis de Reputación Digital:

**Presencia Online:**
- Sitio Web: Profesional y actualizado ✓
- Redes Sociales: Engagement activo ✓
- Listados de Negocio: Verificados y completos ✓

**Sentimiento del Cliente:**
- Rating Promedio: 4.2/5 estrellas
- Volumen de Reseñas: Moderado
- Tasa de Respuesta: Buena (85%)

**Huella Digital:**
- Menciones en Noticias: Cobertura positiva
- Reconocimiento Industrial: Algunos premios
- Performance SEO: Sobre el promedio

**Score de Reputación: 78/100**"""

    def _risk_scoring_response(self) -> str:
        return """Evaluación Integral de Riesgo:

**Análisis de Factores de Riesgo:**
1. **Riesgo Financiero (40%):** MODERADO
   - Liquidez: Adecuada
   - Rentabilidad: Estable
   - Apalancamiento: Manejable

2. **Riesgo Operacional (30%):** BAJO
   - Industria: Sector estable
   - Experiencia: Suficiente
   - Gestión: Competente

3. **Riesgo de Mercado (20%):** MODERADO
   - Competencia: Moderada
   - Demanda: Estable
   - Económico: Cierta volatilidad

4. **Riesgo Reputacional (10%):** BAJO
   - Marca: Fuerte
   - Clientes: Leales
   - Público: Positivo

**Score de Riesgo General: 68/100**
**Recomendación: APROBAR con condiciones**"""

    def _simulation_response(self) -> str:
        scenarios = [
            "Escenario 1: Ingresos +20% → Score mejora a 75/100",
            "Escenario 2: Gastos -15% → Score mejora a 71/100", 
            "Escenario 3: Nuevo Préstamo $50K → Score disminuye a 62/100",
            "Mejor Caso: Mejoras combinadas → Score: 82/100",
            "Peor Caso: Recesión del mercado → Score: 54/100"
        ]
        return "Resultados de Simulación What-If:\n\n" + "\n".join(scenarios)

    def _qa_response(self, question: str) -> str:
        qa_responses = {
            "credit": "El scoring crediticio evalúa la capacidad de pago usando análisis financiero, reputación digital y estabilidad empresarial.",
            "ratio": "Los ratios financieros clave incluyen liquidez corriente, margen de beneficio, ROE y cobertura de deuda.",
            "reputation": "La reputación digital se mide a través de reseñas online, presencia web y análisis de sentimiento.",
            "risk": "Los factores de riesgo incluyen estabilidad financiera, experiencia empresarial y condiciones del mercado."
        }
        
        for key, response in qa_responses.items():
            if key in question.lower():
                return response
        
        return "Basado en nuestro análisis multi-agente, podemos evaluar diversos aspectos del riesgo crediticio para PyMEs ecuatorianas."

    def _general_response(self) -> str:
        return "Análisis completado por el sistema multi-agente SME Scoring. Los resultados incorporan análisis financiero, reputación digital y evaluación de riesgo integral."

class LLMService:
    """Service for managing LLM interactions."""
    
    def __init__(self):
        self.provider = self._determine_provider()
        self.llm = self._setup_llm()
        logger.info(f"LLM Service initialized with provider: {self.provider}")
    
    def _determine_provider(self) -> str:
        """Determine which provider to use based on available credentials."""
        if settings.github_token and settings.github_token != "your-github-token-here":
            return "github"
        else:
            return "demo"
    
    def _setup_llm(self):
        """Setup LLM based on configuration."""
        if self.provider == "demo":
            logger.info("Using demo LLM mode")
            return DemoLLM()
        elif self.provider == "github":
            logger.info("Attempting to setup GitHub Models LLM")
            return self._setup_github_llm()
        else:
            logger.warning("No LLM provider configured, using demo mode")
            return DemoLLM()
    
    def _setup_github_llm(self):
        """Setup GitHub Models LLM."""
        try:
            from langchain_openai import ChatOpenAI
            
            logger.info(f"Configuring GitHub Models with token: {settings.github_token[:10]}...")
            
            llm = ChatOpenAI(
                model=settings.llm_model,
                api_key=settings.github_token,
                base_url=settings.github_models_endpoint,
                temperature=settings.llm_temperature,
                max_tokens=2000
            )
            
            logger.info("GitHub Models LLM configured successfully")
            return llm
            
        except Exception as e:
            logger.error(f"Failed to setup GitHub LLM: {e}")
            logger.info("Falling back to demo mode")
            return DemoLLM()
    
    async def generate_response(self, prompt: str) -> str:
        """Generate response using configured LLM with cache and rate limiting."""
        try:
            # Check cache first
            cache_key = llm_cache.get_hash_key(prompt)
            cached_response = llm_cache.get(cache_key)
            
            if cached_response:
                return cached_response
                
            # Cache miss - generate new response with rate limiting
            if isinstance(self.llm, DemoLLM):
                response = await self.llm.apredict(prompt)
            else:
                # For GitHub Models via LangChain with rate limiting
                async def _make_llm_request():
                    from langchain_core.messages import HumanMessage
                    
                    messages = [HumanMessage(content=prompt)]
                    response_obj = await self.llm.ainvoke(messages)
                    
                    # Extract content from response
                    if hasattr(response_obj, 'content'):
                        return response_obj.content
                    else:
                        return str(response_obj)
                
                # Use rate limiting and retry logic
                response = await with_rate_limit_and_retry(_make_llm_request)
            
            # Save to cache
            llm_cache.set(cache_key, response)
            return response
                    
        except Exception as e:
            error_str = str(e).lower()
            
            # Detectar límites diarios específicamente
            if "86400s exceeded" in error_str or "per day" in error_str or "userbymmodelbyday" in error_str:
                logger.error(f"🚫 DAILY LIMIT EXCEEDED - Switching to DEMO MODE permanently: {e}")
                
                # Cambiar a modo demo permanentemente para esta sesión
                self.llm = DemoLLM()
                logger.info("🎭 Switched to DEMO MODE due to daily rate limit")
                
                # Usar demo para esta respuesta
                demo_response = await self.llm.apredict(prompt)
                llm_cache.set(cache_key, demo_response)
                return demo_response
            
            # Otros errores de rate limit (concurrentes)
            elif "rate limit" in error_str:
                logger.warning(f"Rate limit error, using fallback: {e}")
            else:
                logger.error(f"LLM generation failed after retries: {e}")
            
            # Fallback to demo for any error
            demo_llm = DemoLLM()
            demo_response = await demo_llm.apredict(prompt)
            llm_cache.set(cache_key, demo_response)
            return demo_response
    
    def is_demo_mode(self) -> bool:
        """Check if running in demo mode."""
        return isinstance(self.llm, DemoLLM)
    
    def get_provider(self) -> str:
        """Get current provider name."""
        return self.provider
    
    def get_llm_for_crewai(self):
        """Get LLM instance configured for CrewAI."""
        return self.llm

# Global instance
llm_service = LLMService()
