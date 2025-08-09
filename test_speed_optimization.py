#!/usr/bin/env python3
"""
Test de optimización de velocidad para SME Scoring API
Prueba las mejoras de cache y paralelización implementadas
"""

import asyncio
import aiohttp
import time
import json
from typing import Dict, List

# Configuración del test
BASE_URL = "http://localhost:8000"
TEST_COMPANY = {
    "company_info": {
        "name": "TechStart Speed Test",
        "industry": "Software Development", 
        "years_in_business": 3,
        "employee_count": 15,
        "location": "Quito, Ecuador",
        "website": "https://techstart.ec",
        "social_media": "@techstartec"
    },
    "financial_data": {
        "revenue": 250000,
        "expenses": 180000,
        "assets": 150000,
        "liabilities": 80000,
        "cash_flow": 70000,
        "accounts_receivable": 45000,
        "accounts_payable": 25000,
        "inventory": 15000,
        "payment_history_score": 85
    },
    "requested_amount": 50000
}

async def test_endpoint_speed(session: aiohttp.ClientSession, endpoint: str, data: Dict = None) -> Dict:
    """Test individual endpoint speed."""
    start_time = time.time()
    
    try:
        if data:
            async with session.post(f"{BASE_URL}{endpoint}", json=data) as response:
                result = await response.json()
                status = response.status
        else:
            async with session.get(f"{BASE_URL}{endpoint}") as response:
                result = await response.json()
                status = response.status
        
        execution_time = time.time() - start_time
        
        return {
            "endpoint": endpoint,
            "status": status,
            "execution_time": execution_time,
            "success": status == 200,
            "data": result if status == 200 else None,
            "error": result if status != 200 else None
        }
        
    except Exception as e:
        execution_time = time.time() - start_time
        return {
            "endpoint": endpoint,
            "status": "error",
            "execution_time": execution_time,
            "success": False,
            "error": str(e)
        }

async def run_speed_tests():
    """Execute comprehensive speed tests."""
    print("🚀 SME Scoring Speed Test - Optimización de Cache y Paralelización")
    print("=" * 70)
    
    async with aiohttp.ClientSession() as session:
        
        # Test 1: Health Check básico
        print("\n1️⃣ Testing Health Endpoints...")
        health_tests = [
            "/api/v1/health",
            "/api/v1/cache-stats",
            "/api/v1/metrics"
        ]
        
        for endpoint in health_tests:
            result = await test_endpoint_speed(session, endpoint)
            status_icon = "✅" if result["success"] else "❌"
            print(f"   {status_icon} {endpoint}: {result['execution_time']:.3f}s")
        
        # Test 2: Scoring tradicional vs Fast scoring
        print("\n2️⃣ Testing Scoring Performance...")
        
        # Test scoring tradicional
        print("   📊 Testing Traditional Scoring...")
        traditional_result = await test_endpoint_speed(
            session, "/api/v1/scoring/score", TEST_COMPANY
        )
        traditional_time = traditional_result["execution_time"]
        print(f"   ⏱️ Traditional Scoring: {traditional_time:.3f}s")
        
        # Test fast scoring
        print("   ⚡ Testing Fast Scoring...")
        fast_result = await test_endpoint_speed(
            session, "/api/v1/scoring/score/fast", TEST_COMPANY
        )
        fast_time = fast_result["execution_time"]
        print(f"   ⚡ Fast Scoring: {fast_time:.3f}s")
        
        # Comparación
        if traditional_result["success"] and fast_result["success"]:
            speedup = traditional_time / fast_time if fast_time > 0 else 1
            print(f"   🎯 Speed Improvement: {speedup:.2f}x faster")
        
        # Test 3: Cache effectiveness
        print("\n3️⃣ Testing Cache Effectiveness...")
        
        # Primer request (cache miss)
        first_request = await test_endpoint_speed(
            session, "/api/v1/scoring/score/fast", TEST_COMPANY
        )
        print(f"   🔄 First Request (Cache Miss): {first_request['execution_time']:.3f}s")
        
        # Segundo request (debería ser cache hit)
        second_request = await test_endpoint_speed(
            session, "/api/v1/scoring/score/fast", TEST_COMPANY
        )
        print(f"   ⚡ Second Request (Cache Hit): {second_request['execution_time']:.3f}s")
        
        # Cache stats
        cache_stats = await test_endpoint_speed(session, "/api/v1/cache-stats")
        if cache_stats["success"]:
            stats = cache_stats["data"]["cache_stats"]
            hit_rate = stats.get("hit_rate", 0)
            print(f"   📈 Cache Hit Rate: {hit_rate}%")
            print(f"   💾 Cache Entries: {stats.get('cache_size', 0)}")
        
        # Test 4: Parallel agent execution test
        print("\n4️⃣ Testing Parallel vs Sequential Agent Execution...")
        
        # Simulación de requests paralelos
        parallel_start = time.time()
        parallel_tasks = [
            test_endpoint_speed(session, "/api/v1/scoring/score/fast", TEST_COMPANY)
            for _ in range(3)
        ]
        parallel_results = await asyncio.gather(*parallel_tasks)
        parallel_total = time.time() - parallel_start
        
        print(f"   🔄 3 Parallel Requests: {parallel_total:.3f}s total")
        avg_parallel = sum(r["execution_time"] for r in parallel_results) / len(parallel_results)
        print(f"   ⚡ Average Individual Time: {avg_parallel:.3f}s")
        
        # Test 5: Stress test rápido
        print("\n5️⃣ Mini Stress Test...")
        stress_start = time.time()
        stress_tasks = [
            test_endpoint_speed(session, "/api/v1/scoring/score/fast", TEST_COMPANY)
            for _ in range(5)
        ]
        stress_results = await asyncio.gather(*stress_tasks)
        stress_total = time.time() - stress_start
        
        successful = sum(1 for r in stress_results if r["success"])
        print(f"   📊 5 Concurrent Requests: {successful}/5 successful")
        print(f"   ⏱️ Total Time: {stress_total:.3f}s")
        print(f"   ⚡ Requests/Second: {5/stress_total:.2f}")
        
        # Resumen final
        print("\n" + "=" * 70)
        print("📋 RESUMEN DE OPTIMIZACIÓN")
        print("=" * 70)
        
        if fast_result["success"] and traditional_result["success"]:
            print(f"✅ Fast Scoring funcional: {fast_time:.3f}s")
            print(f"📈 Mejora de velocidad: {speedup:.2f}x")
            
        if cache_stats["success"]:
            stats = cache_stats["data"]["cache_stats"]
            print(f"💾 Cache efectivo: {stats.get('hit_rate', 0)}% hit rate")
            print(f"🎯 Tiempo ahorrado estimado: {stats.get('hits', 0) * 1.5:.1f}s")
        
        print(f"🚀 Throughput: {5/stress_total:.2f} requests/second")
        
        # Verificar si cumple objetivos
        objectives_met = []
        if fast_time < 5.0:
            objectives_met.append("✅ Fast scoring < 5s")
        else:
            objectives_met.append("❌ Fast scoring > 5s")
            
        if cache_stats["success"] and stats.get("hit_rate", 0) > 0:
            objectives_met.append("✅ Cache funcionando")
        else:
            objectives_met.append("❌ Cache no efectivo")
            
        if successful >= 4:
            objectives_met.append("✅ Concurrencia estable")
        else:
            objectives_met.append("❌ Problemas de concurrencia")
        
        print("\n🎯 OBJETIVOS:")
        for objective in objectives_met:
            print(f"   {objective}")

if __name__ == "__main__":
    print("Iniciando test de optimización de velocidad...")
    print("Asegúrate de que el servidor esté ejecutándose en http://localhost:8000")
    print()
    
    try:
        asyncio.run(run_speed_tests())
    except KeyboardInterrupt:
        print("\n❌ Test interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌ Error durante el test: {e}")
    
    print("\n🏁 Test completado!")
