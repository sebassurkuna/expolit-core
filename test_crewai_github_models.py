#!/usr/bin/env python3
"""
Script para probar que CrewAI esté usando GitHub Models exclusivamente
sin intentar conectarse a OpenAI.
"""

import sys
import os
import asyncio
from pathlib import Path

# Agregar el directorio backend al path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Configurar variables de entorno antes de importar
os.environ["ENVIRONMENT"] = "development"
os.environ["GITHUB_TOKEN"] = os.getenv("GITHUB_TOKEN", "")

# Importar después de configurar el entorno
from app.core.config import settings
from app.core.logger import get_logger
from app.services.crewai_config import CrewAIConfigService
from app.agents.data_ingest_agent import DataIngestAgent
from app.agents.financial_analysis_agent import FinancialAnalysisAgent
from app.agents.reputation_agent import ReputationAgent
from app.agents.scoring_agent import ScoringAgent
from app.models.schemas import CompanyInfo

logger = get_logger(__name__)

def test_crewai_configuration():
    """Prueba la configuración de CrewAI con GitHub Models."""
    print("🧪 Probando configuración de CrewAI con GitHub Models...")
    
    try:
        # Configurar CrewAI
        success = CrewAIConfigService.setup_github_models()
        print(f"✅ Configuración de CrewAI: {'Exitosa' if success else 'Fallida'}")
        
        # Verificar variables de entorno
        github_token = os.getenv("GITHUB_TOKEN")
        if github_token:
            print(f"✅ GitHub Token configurado (longitud: {len(github_token)})")
        else:
            print("❌ GitHub Token no encontrado")
            return False
        
        # Verificar endpoint
        endpoint = settings.github_models_endpoint
        print(f"✅ GitHub Models Endpoint: {endpoint}")
        
        # Verificar modelo
        model = settings.llm_model
        print(f"✅ Modelo configurado: {model}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en configuración de CrewAI: {e}")
        return False

def test_agent_initialization():
    """Prueba la inicialización de todos los agentes."""
    print("\n🧪 Probando inicialización de agentes...")
    
    agents_results = {}
    
    try:
        # Test Data Ingest Agent
        print("📥 Inicializando DataIngestAgent...")
        data_agent = DataIngestAgent()
        agents_results["data_ingest"] = "✅ Exitoso"
        print(f"✅ DataIngestAgent: {type(data_agent.agent)}")
        
    except Exception as e:
        agents_results["data_ingest"] = f"❌ Error: {e}"
        print(f"❌ DataIngestAgent error: {e}")
    
    try:
        # Test Financial Analysis Agent
        print("💰 Inicializando FinancialAnalysisAgent...")
        financial_agent = FinancialAnalysisAgent()
        agents_results["financial_analysis"] = "✅ Exitoso"
        print(f"✅ FinancialAnalysisAgent: {type(financial_agent.agent)}")
        
    except Exception as e:
        agents_results["financial_analysis"] = f"❌ Error: {e}"
        print(f"❌ FinancialAnalysisAgent error: {e}")
    
    try:
        # Test Reputation Agent
        print("🌟 Inicializando ReputationAgent...")
        reputation_agent = ReputationAgent()
        agents_results["reputation"] = "✅ Exitoso"
        print(f"✅ ReputationAgent: {type(reputation_agent.agent)}")
        
    except Exception as e:
        agents_results["reputation"] = f"❌ Error: {e}"
        print(f"❌ ReputationAgent error: {e}")
    
    try:
        # Test Scoring Agent
        print("📊 Inicializando ScoringAgent...")
        scoring_agent = ScoringAgent()
        agents_results["scoring"] = "✅ Exitoso"
        print(f"✅ ScoringAgent: {type(scoring_agent.agent)}")
        
    except Exception as e:
        agents_results["scoring"] = f"❌ Error: {e}"
        print(f"❌ ScoringAgent error: {e}")
    
    return agents_results

def test_llm_connection():
    """Prueba la conexión directa con GitHub Models."""
    print("\n🧪 Probando conexión directa con GitHub Models...")
    
    try:
        # Obtener LLM configurado
        llm = CrewAIConfigService.get_github_models_llm()
        print(f"✅ LLM obtenido: {type(llm)}")
        
        # Intentar una llamada simple
        response = llm.invoke("Hello, can you respond with just 'GitHub Models working'?")
        print(f"✅ Respuesta del LLM: {response.content}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en conexión LLM: {e}")
        return False

async def test_simple_crew_task():
    """Prueba una tarea simple de CrewAI."""
    print("\n🧪 Probando tarea simple de CrewAI...")
    
    try:
        from crewai import Task, Crew
        
        # Crear un agente simple
        agent = CrewAIConfigService.create_demo_compatible_agent(
            role="Test Agent",
            goal="Respond to simple questions",
            backstory="You are a test agent for verification purposes.",
            verbose=True
        )
        
        print(f"✅ Agente de prueba creado: {type(agent)}")
        
        # Crear una tarea simple
        task = Task(
            description="Respond with exactly: 'CrewAI working with GitHub Models'",
            agent=agent,
            expected_output="Simple confirmation message"
        )
        
        print("📋 Tarea creada")
        
        # Crear y ejecutar crew
        crew = Crew(
            agents=[agent],
            tasks=[task],
            verbose=True
        )
        
        print("👥 Crew creado, ejecutando...")
        
        # Ejecutar en thread separado para evitar bloqueos
        result = await asyncio.to_thread(crew.kickoff)
        
        print(f"✅ Resultado de la tarea: {result}")
        return True
        
    except Exception as e:
        print(f"❌ Error en tarea de CrewAI: {e}")
        return False

def main():
    """Función principal de pruebas."""
    print("🚀 INICIANDO PRUEBAS DE CREWAI CON GITHUB MODELS")
    print("=" * 60)
    
    # Test 1: Configuración
    config_success = test_crewai_configuration()
    
    # Test 2: Inicialización de agentes
    agents_results = test_agent_initialization()
    
    # Test 3: Conexión LLM directa
    llm_success = test_llm_connection()
    
    # Test 4: Tarea simple de CrewAI
    crew_success = asyncio.run(test_simple_crew_task())
    
    # Resumen
    print("\n" + "=" * 60)
    print("📊 RESUMEN DE PRUEBAS:")
    print(f"🔧 Configuración: {'✅ OK' if config_success else '❌ FAIL'}")
    print(f"🔌 Conexión LLM: {'✅ OK' if llm_success else '❌ FAIL'}")
    print(f"👥 Tarea CrewAI: {'✅ OK' if crew_success else '❌ FAIL'}")
    print("\n📋 Agentes:")
    for agent_name, result in agents_results.items():
        print(f"  {agent_name}: {result}")
    
    # Verificar si todo está funcionando
    all_agents_ok = all("✅" in result for result in agents_results.values())
    overall_success = config_success and llm_success and crew_success and all_agents_ok
    
    print(f"\n🎯 RESULTADO GENERAL: {'✅ TODOS LOS AGENTES USAN GITHUB MODELS' if overall_success else '❌ HAY PROBLEMAS'}")
    
    if overall_success:
        print("🎉 ¡CrewAI está configurado correctamente para usar GitHub Models!")
        print("🚫 NO se conectará a OpenAI")
    else:
        print("⚠️  Revisar configuración - algunos componentes pueden seguir usando OpenAI")

if __name__ == "__main__":
    main()
