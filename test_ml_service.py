#!/usr/bin/env python3
"""
Script para probar el ML Service y verificar que no hay errores de índice.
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

# Importar después de configurar el entorno
from app.core.config import settings
from app.core.logger import get_logger
from app.services.ml_service import MLService
from app.models.schemas import FinancialData, DigitalReputationData

logger = get_logger(__name__)

async def test_ml_service():
    """Prueba el ML Service con datos de ejemplo."""
    print("🧪 Probando ML Service...")
    
    try:
        # Crear instancia del servicio
        ml_service = MLService()
        print(f"✅ ML Service inicializado")
        print(f"📊 Modelo: {type(ml_service.model)}")
        print(f"🔢 Scaler: {type(ml_service.scaler)}")
        print(f"📋 Features: {ml_service.feature_names}")
        
        # Crear datos de prueba
        financial_data = FinancialData(
            revenue=250000.0,
            expenses=180000.0,
            assets=150000.0,
            liabilities=80000.0,
            cash_flow=70000.0,
            payment_history_score=85.0
        )
        
        reputation_data = DigitalReputationData(
            web_presence_score=75.0,
            sentiment_score=0.6,
            online_reviews_count=25,
            average_rating=4.2,
            review_sources=["Google", "Facebook"],
            social_media_mentions=15,
            news_mentions=3
        )
        
        print("\n💰 Datos Financieros:")
        print(f"  Revenue: ${financial_data.revenue:,.2f}")
        print(f"  Expenses: ${financial_data.expenses:,.2f}")
        print(f"  Assets: ${financial_data.assets:,.2f}")
        print(f"  Liabilities: ${financial_data.liabilities:,.2f}")
        print(f"  Cash Flow: ${financial_data.cash_flow:,.2f}")
        print(f"  Payment History: {financial_data.payment_history_score}/100")
        
        print("\n🌟 Datos de Reputación:")
        print(f"  Web Presence: {reputation_data.web_presence_score}/100")
        print(f"  Sentiment: {reputation_data.sentiment_score}")
        print(f"  Reviews Count: {reputation_data.online_reviews_count}")
        print(f"  Average Rating: {reputation_data.average_rating}/5")
        
        # Probar predicción
        print("\n🔮 Ejecutando predicción...")
        result = await ml_service.predict_risk_score(
            financial_data=financial_data,
            reputation_data=reputation_data,
            years_in_business=5,
            employee_count=12
        )
        
        print("\n🎯 RESULTADO:")
        print(f"  Score: {result['score']}/100")
        print(f"  Risk Level: {result['risk_level']}")
        print(f"  Confidence: {result['confidence']:.3f}")
        print(f"  Credit Amount: ${result['recommended_credit_amount']:,.2f}")
        
        print("\n📊 Risk Probabilities:")
        for risk_type, prob in result['risk_probabilities'].items():
            print(f"  {risk_type.capitalize()}: {prob:.3f}")
        
        print("\n🔍 Top Features (importance):")
        sorted_features = sorted(
            result['feature_importance'].items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:5]
        for feature, importance in sorted_features:
            print(f"  {feature}: {importance:.4f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en ML Service: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_edge_cases():
    """Prueba casos extremos."""
    print("\n🧪 Probando casos extremos...")
    
    ml_service = MLService()
    
    # Caso 1: Empresa con datos mínimos
    print("\n📉 Caso 1: Empresa con datos mínimos")
    try:
        financial_data = FinancialData(
            revenue=10000.0,
            expenses=12000.0,  # Pérdidas
            assets=5000.0,
            liabilities=8000.0,  # Más deudas que activos
            cash_flow=-2000.0,  # Flujo negativo
            payment_history_score=30.0  # Mal historial
        )
        
        reputation_data = DigitalReputationData(
            web_presence_score=20.0,
            sentiment_score=-0.3,
            online_reviews_count=2,
            average_rating=2.1,
            review_sources=["Google"],
            social_media_mentions=1,
            news_mentions=0
        )
        
        result = await ml_service.predict_risk_score(
            financial_data=financial_data,
            reputation_data=reputation_data,
            years_in_business=1,
            employee_count=2
        )
        
        print(f"  ✅ Score: {result['score']}/100 (Risk: {result['risk_level']})")
        
    except Exception as e:
        print(f"  ❌ Error en caso mínimo: {e}")
    
    # Caso 2: Empresa excelente
    print("\n📈 Caso 2: Empresa excelente")
    try:
        financial_data = FinancialData(
            revenue=1000000.0,
            expenses=600000.0,
            assets=800000.0,
            liabilities=200000.0,
            cash_flow=400000.0,
            payment_history_score=98.0
        )
        
        reputation_data = DigitalReputationData(
            web_presence_score=95.0,
            sentiment_score=0.9,
            online_reviews_count=150,
            average_rating=4.8,
            review_sources=["Google", "Facebook", "TripAdvisor"],
            social_media_mentions=50,
            news_mentions=10
        )
        
        result = await ml_service.predict_risk_score(
            financial_data=financial_data,
            reputation_data=reputation_data,
            years_in_business=15,
            employee_count=50
        )
        
        print(f"  ✅ Score: {result['score']}/100 (Risk: {result['risk_level']})")
        
    except Exception as e:
        print(f"  ❌ Error en caso excelente: {e}")

def main():
    """Función principal de pruebas."""
    print("🚀 INICIANDO PRUEBAS DE ML SERVICE")
    print("=" * 50)
    
    # Test básico
    basic_success = asyncio.run(test_ml_service())
    
    # Test casos extremos
    asyncio.run(test_edge_cases())
    
    print("\n" + "=" * 50)
    print(f"📊 RESULTADO GENERAL: {'✅ ML SERVICE OK' if basic_success else '❌ HAY PROBLEMAS'}")
    
    if basic_success:
        print("🎉 ¡ML Service funciona correctamente!")
        print("🚫 Error de índice solucionado")
    else:
        print("⚠️  Revisar logs para detalles del error")

if __name__ == "__main__":
    main()
