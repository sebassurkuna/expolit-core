#!/usr/bin/env python3
"""
Test script to verify GitHub Models daily limit handling
and demo mode functionality.
"""

import asyncio
import json
from datetime import datetime
from app.services.llm_service import llm_service
from app.models.schemas import ScoringRequest, CompanyInfo, FinancialData
from app.api.scoring_routes import _generate_fallback_fast_score

async def test_github_models_limits():
    """Test GitHub Models limits and fallback behavior."""
    
    print("🧪 Testing GitHub Models Daily Limit Handling...")
    print("=" * 60)
    
    # Test 1: Check current LLM service mode
    print("\n1️⃣ Testing LLM Service Mode:")
    is_demo = llm_service.is_demo_mode()
    print(f"   Demo Mode: {'✅ YES' if is_demo else '❌ NO'}")
    
    # Test 2: Try a simple LLM call to detect rate limits
    print("\n2️⃣ Testing LLM Call:")
    try:
        response = await llm_service.generate_response("Test: respond with just 'OK'")
        print(f"   Response: {response[:50]}...")
        print("   Status: ✅ LLM call successful")
    except Exception as e:
        error_str = str(e).lower()
        if "86400s exceeded" in error_str:
            print(f"   Status: 🚫 DAILY LIMIT EXCEEDED")
            print(f"   Error: {e}")
        elif "rate limit" in error_str:
            print(f"   Status: ⚠️ RATE LIMITED")
            print(f"   Error: {e}")
        else:
            print(f"   Status: ❌ OTHER ERROR")
            print(f"   Error: {e}")
    
    # Test 3: Test demo scoring (should always work)
    print("\n3️⃣ Testing Demo Scoring (Fallback):")
    try:
        test_request = ScoringRequest(
            company_info=CompanyInfo(
                name="Test Company",
                industry="technology",
                years_in_business=3,
                employee_count=15,
                location="Test Location"
            ),
            financial_data=FinancialData(
                revenue=250000,
                expenses=180000,
                assets=150000,
                liabilities=80000,
                cash_flow=70000,
                payment_history_score=85
            ),
            requested_amount=50000
        )
        
        result = await _generate_fallback_fast_score(test_request, "test-demo-123")
        
        print("   ✅ Demo scoring successful!")
        print(f"   Score: {result.score}")
        print(f"   Risk Level: {result.risk_level}")
        print(f"   Confidence: {result.confidence}")
        
    except Exception as e:
        print(f"   ❌ Demo scoring failed: {e}")
    
    # Summary and recommendations
    print("\n" + "=" * 60)
    print("📊 SUMMARY & RECOMMENDATIONS:")
    
    if is_demo or "86400s exceeded" in str(locals().get('e', '')).lower():
        print("🎭 DEMO MODE RECOMMENDED:")
        print("   • Use endpoint: POST /api/v1/scoring/score/demo")
        print("   • This endpoint never calls LLM APIs")
        print("   • Perfect for hackathon demonstrations")
        print("   • Instant responses with realistic data")
    else:
        print("🤖 LLM MODE AVAILABLE:")
        print("   • GitHub Models API is working")
        print("   • Use endpoint: POST /api/v1/scoring/score/fast")
        print("   • Rate limiting is active (max 2 concurrent)")
    
    print(f"\n⏰ Test completed at: {datetime.now().strftime('%H:%M:%S')}")

if __name__ == "__main__":
    print("🚀 Starting GitHub Models Limit Test...")
    asyncio.run(test_github_models_limits())
