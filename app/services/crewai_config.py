import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

import os
from typing import Any
from app.core.config import settings
from app.core.logger import get_logger

logger = get_logger(__name__)

class CrewAIConfigService:
    """Servicio para configurar CrewAI con GitHub Models eliminando completamente dependencias de OpenAI."""
    
    _configured = False
    
    @classmethod
    def setup_github_models(cls):
        """Configura globalmente CrewAI para usar GitHub Models eliminando OpenAI."""
        if cls._configured:
            return True
            
        try:
            # ELIMINAR completamente cualquier referencia a OpenAI
            # Remover variables de OpenAI si existen
            for key in ['OPENAI_API_KEY', 'OPENAI_API_BASE', 'OPENAI_ORG_ID']:
                if key in os.environ:
                    del os.environ[key]
            
            # Configurar variables de entorno específicas para GitHub Models
            os.environ["GITHUB_TOKEN"] = settings.github_token
            os.environ["GITHUB_MODELS_ENDPOINT"] = settings.github_models_endpoint
            os.environ["LITELLM_LOG"] = "ERROR"  # Reducir logs de LiteLLM
            
            # Configurar LiteLLM específicamente para GitHub Models
            try:
                import litellm
                
                # Configuración global de LiteLLM para GitHub Models
                litellm.api_key = settings.github_token
                litellm.api_base = settings.github_models_endpoint
                litellm.set_verbose = False
                
                # Configurar el mapeo de modelos para usar GitHub Models
                litellm.model_list = [
                    {
                        "model_name": "gpt-4o", 
                        "litellm_params": {
                            "model": "gpt-4o",
                            "api_base": settings.github_models_endpoint,
                            "api_key": settings.github_token,
                            "custom_llm_provider": "openai"
                        }
                    }
                ]
                
                # Configurar headers personalizados para GitHub Models
                litellm.api_type = "openai"
                litellm.openai_api_base = settings.github_models_endpoint
                litellm.openai_api_key = settings.github_token
                
                logger.info("✅ LiteLLM configurado específicamente para GitHub Models")
                
            except ImportError:
                logger.warning("LiteLLM no disponible - usando configuración de entorno")
            except Exception as e:
                logger.warning(f"Error en configuración avanzada de LiteLLM: {e}")
            
            cls._configured = True
            logger.info("✅ CrewAI configurado globalmente para usar SOLO GitHub Models")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error configurando CrewAI para GitHub Models: {e}")
            return False
    
    @classmethod
    def get_github_models_llm(cls):
        """Obtiene una instancia de LLM configurada ESPECÍFICAMENTE para GitHub Models."""
        # Asegurar que la configuración esté aplicada
        cls.setup_github_models()
        
        try:
            from langchain_openai import ChatOpenAI
            
            # Crear LLM configurado específicamente para GitHub Models
            # IMPORTANTE: Usar GitHub Models endpoint como base_url
            llm = ChatOpenAI(
                model=settings.llm_model,
                api_key=settings.github_token,
                base_url=settings.github_models_endpoint,  # Usar base_url en lugar de openai_api_base
                temperature=settings.llm_temperature,
                max_tokens=2000,
                timeout=60
            )
            
            logger.info(f"✅ LLM creado para GitHub Models: {settings.llm_model}")
            return llm
            
        except Exception as e:
            logger.error(f"❌ Error creando LLM para GitHub Models: {e}")
            # Fallback a demo LLM
            from app.services.llm_service import llm_service
            return llm_service.get_llm_for_crewai()
    
    @classmethod
    def get_litellm_config(cls):
        """Obtiene configuración específica de LiteLLM para GitHub Models."""
        cls.setup_github_models()
        
        return {
            "model": settings.llm_model,
            "api_key": settings.github_token,
            "base_url": settings.github_models_endpoint,
            "provider": "openai",  # GitHub Models usa API compatible con OpenAI
            "temperature": settings.llm_temperature,
            "max_tokens": 2000
        }
    
    @classmethod
    def create_crewai_compatible_llm(cls):
        """Crea un LLM específicamente compatible con CrewAI usando GitHub Models."""
        try:
            # Configurar globalmente
            cls.setup_github_models()
            
            # Importar después de la configuración
            import litellm
            
            # Configurar el completion wrapper de LiteLLM
            def github_models_completion(**kwargs):
                # Forzar el uso de GitHub Models
                kwargs["api_key"] = settings.github_token
                kwargs["api_base"] = settings.github_models_endpoint
                kwargs["model"] = settings.llm_model
                
                # Llamar a litellm.completion con configuración de GitHub Models
                return litellm.completion(**kwargs)
            
            # Reemplazar temporalmente el método completion
            original_completion = litellm.completion
            litellm.completion = github_models_completion
            
            # Crear LLM con configuración personalizada
            llm = cls.get_github_models_llm()
            
            # Restaurar método original
            litellm.completion = original_completion
            
            logger.info("✅ LLM compatible con CrewAI creado usando GitHub Models")
            return llm
            
        except Exception as e:
            logger.error(f"❌ Error creando LLM compatible con CrewAI: {e}")
            return cls.get_github_models_llm()
    
    @classmethod
    def create_demo_compatible_agent(cls, role: str, goal: str, backstory: str, verbose: bool = True):
        """Crea un agente CrewAI compatible con GitHub Models eliminando OpenAI."""
        try:
            from crewai import Agent
            
            # Configurar para GitHub Models ANTES de crear el agente
            cls.setup_github_models()
            
            # Obtener LLM configurado específicamente para GitHub Models
            llm = cls.create_crewai_compatible_llm()
            
            agent = Agent(
                role=role,
                goal=goal,
                backstory=backstory,
                verbose=verbose,
                allow_delegation=False,
                llm=llm
            )
            
            logger.info(f"✅ Agente CrewAI creado con GitHub Models: {role}")
            return agent
            
        except Exception as e:
            logger.error(f"❌ Error creando agente CrewAI: {e}")
            # En caso de error, crear un agente mock
            return cls._create_mock_agent(role, goal, backstory)
    
    @classmethod
    def _create_mock_agent(cls, role: str, goal: str, backstory: str):
        """Crea un agente mock para modo demo."""
        class MockAgent:
            def __init__(self, role, goal, backstory):
                self.role = role
                self.goal = goal
                self.backstory = backstory
                self.verbose = True
                self.allow_delegation = False
                
            def execute_task(self, task_description: str):
                return f"Mock execution for {self.role}: {task_description}"
                
        return MockAgent(role, goal, backstory)

# Configurar automáticamente al importar - FORZAR GitHub Models
try:
    CrewAIConfigService.setup_github_models()
    logger.info("🚀 CrewAI configurado automáticamente para GitHub Models")
except Exception as e:
    logger.error(f"❌ Error en configuración automática: {e}")
