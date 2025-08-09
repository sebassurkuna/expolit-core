#!/usr/bin/env python3
"""
Test específico para verificar el manejo de Rate Limits en SME Scoring API
"""

import asyncio
import aiohttp
import time
import json
from typing import Dict

BASE_URL = "http://localhost:8000"

TEST_COMPANY = {
    "company_info": {
        "name": "Rate Limit Test Company",
        "industry": "technology", 
        "years_in_business": 3,
        "employee_count": 10,
        "location": "Quito, Ecuador"
    },
    "financial_data": {
        "revenue": 150000,
        "expenses": 120000,
        "assets": 100000,
        "liabilities": 50000,
        "cash_flow": 30000,
        "accounts_receivable": 25000,
        "accounts_payable": 15000,
        "inventory": 10000,
        "payment_history_score": 75
    },
    "requested_amount": 30000
}

async def test_rate_limiting():
    """Test rate limiting functionality."""
    print("🚨 TESTING RATE LIMIT HANDLING")
    print("=" * 50)
    
    async with aiohttp.ClientSession() as session:
        
        # 1. Check initial rate limit status
        print("\n1️⃣ Checking initial rate limit status...")
        async with session.get(f"{BASE_URL}/api/v1/rate-limit-status") as response:
            if response.status == 200:
                data = await response.json()
                print(f"   ✅ Rate limiter status: {data['rate_limiter']}")
                print(f"   📊 Requests available: {data['rate_limiter']['requests_available']}")
            else:
                print(f"   ❌ Failed to get rate limit status: {response.status}")
                return
        
        # 2. Test cache stats
        print("\n2️⃣ Checking cache stats...")
        async with session.get(f"{BASE_URL}/api/v1/cache-stats") as response:
            if response.status == 200:
                data = await response.json()
                print(f"   ✅ Cache stats: {data['cache_stats']}")
            else:
                print(f"   ❌ Failed to get cache stats: {response.status}")
        
        # 3. Test single fast scoring request
        print("\n3️⃣ Testing single fast scoring request...")
        start_time = time.time()
        
        async with session.post(
            f"{BASE_URL}/api/v1/scoring/score/fast", 
            json=TEST_COMPANY
        ) as response:
            execution_time = time.time() - start_time
            
            if response.status == 200:
                data = await response.json()
                print(f"   ✅ Fast scoring successful: {execution_time:.2f}s")
                print(f"   📊 Score: {data['score']}, Risk: {data['risk_level']}")
            else:
                error_data = await response.json()
                print(f"   ❌ Fast scoring failed: {response.status}")
                print(f"   💥 Error: {error_data}")
        
        # 4. Test rapid requests to trigger rate limiting
        print("\n4️⃣ Testing rapid requests (may trigger rate limiting)...")
        
        tasks = []
        for i in range(3):
            task = asyncio.create_task(
                make_scoring_request(session, f"Rapid Test Company {i+1}")
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        successes = 0
        failures = 0
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"   ❌ Request {i+1}: Exception - {result}")
                failures += 1
            elif result['success']:
                print(f"   ✅ Request {i+1}: Success - {result['execution_time']:.2f}s")
                successes += 1
            else:
                print(f"   ⚠️ Request {i+1}: Failed - {result['status']}")
                failures += 1
        
        print(f"\n   📊 Results: {successes} successful, {failures} failed")
        
        # 5. Check rate limit status after rapid requests
        print("\n5️⃣ Checking rate limit status after rapid requests...")
        await asyncio.sleep(0.5)  # Small delay
        
        async with session.get(f"{BASE_URL}/api/v1/rate-limit-status") as response:
            if response.status == 200:
                data = await response.json()
                print(f"   📊 Rate limiter after requests: {data['rate_limiter']}")
                print(f"   ⚠️ Is limited: {data['rate_limiter']['is_limited']}")
            else:
                print(f"   ❌ Failed to get rate limit status: {response.status}")
        
        # 6. Test cache effectiveness
        print("\n6️⃣ Testing cache effectiveness...")
        
        # Same request twice
        company_data = TEST_COMPANY.copy()
        company_data['company_info']['name'] = "Cache Test Company"
        
        # First request
        start_time = time.time()
        async with session.post(
            f"{BASE_URL}/api/v1/scoring/score/fast", 
            json=company_data
        ) as response:
            first_time = time.time() - start_time
            first_success = response.status == 200
        
        await asyncio.sleep(0.1)  # Small delay
        
        # Second request (should be faster due to cache)
        start_time = time.time()
        async with session.post(
            f"{BASE_URL}/api/v1/scoring/score/fast", 
            json=company_data
        ) as response:
            second_time = time.time() - start_time
            second_success = response.status == 200
        
        if first_success and second_success:
            speedup = first_time / second_time if second_time > 0 else 1
            print(f"   ✅ Cache test successful")
            print(f"   ⏱️ First request: {first_time:.2f}s")
            print(f"   ⚡ Second request: {second_time:.2f}s")
            print(f"   🚀 Speedup: {speedup:.1f}x")
        else:
            print(f"   ❌ Cache test failed")
        
        # 7. Final cache stats
        print("\n7️⃣ Final cache statistics...")
        async with session.get(f"{BASE_URL}/api/v1/cache-stats") as response:
            if response.status == 200:
                data = await response.json()
                stats = data['cache_stats']
                print(f"   📊 Final cache stats:")
                print(f"   💾 Cache size: {stats['cache_size']}")
                print(f"   🎯 Hit rate: {stats['hit_rate']}%")
                print(f"   ⏰ Time saved: {stats['hits'] * 1.5:.1f}s estimated")
            else:
                print(f"   ❌ Failed to get final cache stats")

async def make_scoring_request(session, company_name):
    """Make a single scoring request."""
    try:
        company_data = TEST_COMPANY.copy()
        company_data['company_info']['name'] = company_name
        
        start_time = time.time()
        async with session.post(
            f"{BASE_URL}/api/v1/scoring/score/fast", 
            json=company_data
        ) as response:
            execution_time = time.time() - start_time
            
            return {
                "success": response.status == 200,
                "status": response.status,
                "execution_time": execution_time,
                "company": company_name
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "company": company_name
        }

if __name__ == "__main__":
    print("🚨 Rate Limiting Test for SME Scoring API")
    print("⚠️ Asegúrate de que el servidor esté ejecutándose en http://localhost:8000")
    print()
    
    try:
        asyncio.run(test_rate_limiting())
        print("\n🏁 Rate limiting test completed!")
        print("\n📋 INTERPRETACIÓN DE RESULTADOS:")
        print("✅ Si los requests rápidos fallan pero luego funcionan = Rate limiting trabajando")
        print("⚡ Si las segundas requests son más rápidas = Cache funcionando")
        print("🛡️ Si hay fallbacks automáticos = Sistema robusto")
        
    except KeyboardInterrupt:
        print("\n❌ Test interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌ Error durante el test: {e}")
