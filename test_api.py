#!/usr/bin/env python3
"""
Quick test script for the SME Scoring Backend API
This script tests all major endpoints with sample data
"""

import asyncio
import json
import httpx
from typing import Dict, Any

# API Base URL
BASE_URL = "http://localhost:8000"

# Sample company data for testing
SAMPLE_COMPANY = {
    "company_info": {
        "name": "TechStart Ecuador",
        "ruc": "1790123456001",
        "industry": "technology",
        "years_in_business": 3,
        "employee_count": 15,
        "location": "Quito",
        "website": "www.techstart.com.ec",
        "social_media": {
            "facebook": "facebook.com/techstart",
            "instagram": "@techstart_ec"
        }
    },
    "financial_data": {
        "revenue": 500000.0,
        "expenses": 400000.0,
        "assets": 600000.0,
        "liabilities": 300000.0,
        "cash_flow": 100000.0,
        "payment_history_score": 85.0
    },
    "digital_reputation": {
        "online_reviews_count": 25,
        "average_rating": 4.2,
        "social_media_followers": 500,
        "web_presence_score": 75.0,
        "sentiment_score": 0.7
    }
}

SAMPLE_SCENARIOS = {
    "revenue_growth": {
        "financial.revenue": {"percentage_change": 20}
    },
    "cost_reduction": {
        "financial.expenses": {"percentage_change": -10}
    },
    "reputation_boost": {
        "reputation.average_rating": {"percentage_change": 15},
        "reputation.web_presence_score": {"percentage_change": 20}
    }
}


async def test_health_check():
    """Test health check endpoint."""
    print("🏥 Testing health check...")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BASE_URL}/api/v1/health")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Health check passed: {data['status']}")
                return True
            else:
                print(f"❌ Health check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Health check error: {e}")
            return False


async def test_scoring_endpoint():
    """Test scoring endpoint."""
    print("\n🎯 Testing scoring endpoint...")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/scoring/score",
                json=SAMPLE_COMPANY,
                timeout=30.0
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Scoring successful!")
                print(f"   Score: {data['score']}/100")
                print(f"   Risk Level: {data['risk_level']}")
                print(f"   Recommended Credit: ${data['recommended_credit_amount']:,.2f}")
                print(f"   Confidence: {data['confidence']:.1%}")
                return data
            else:
                print(f"❌ Scoring failed: {response.status_code}")
                print(f"   Error: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Scoring error: {e}")
            return None


async def test_simulation_endpoint():
    """Test simulation endpoint."""
    print("\n🎮 Testing simulation endpoint...")
    async with httpx.AsyncClient() as client:
        try:
            simulation_request = {
                "base_scoring_request": SAMPLE_COMPANY,
                "scenarios": SAMPLE_SCENARIOS
            }
            response = await client.post(
                f"{BASE_URL}/api/v1/simulation/simulate",
                json=simulation_request,
                timeout=30.0
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Simulation successful!")
                print(f"   Base Score: {data['base_score']['score']}/100")
                for scenario, results in data['scenario_results'].items():
                    estimated_score = results.get('estimated_score', 0)
                    print(f"   {scenario}: {estimated_score}/100")
                return data
            else:
                print(f"❌ Simulation failed: {response.status_code}")
                print(f"   Error: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Simulation error: {e}")
            return None


async def test_qa_endpoint(scoring_result: Dict[str, Any] = None):
    """Test Q&A endpoint."""
    print("\n💬 Testing Q&A endpoint...")
    async with httpx.AsyncClient() as client:
        try:
            qa_request = {
                "question": "Why did I receive this risk rating and how can I improve it?",
                "scoring_result": scoring_result
            }
            response = await client.post(
                f"{BASE_URL}/api/v1/qa/ask",
                json=qa_request,
                timeout=30.0
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Q&A successful!")
                print(f"   Answer: {data['answer'][:200]}...")
                print(f"   Confidence: {data['confidence']:.1%}")
                return data
            else:
                print(f"❌ Q&A failed: {response.status_code}")
                print(f"   Error: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Q&A error: {e}")
            return None


async def test_agent_endpoints():
    """Test individual agent endpoints."""
    print("\n🤖 Testing individual agent endpoints...")
    async with httpx.AsyncClient() as client:
        try:
            # Test data ingestion agent
            response = await client.post(
                f"{BASE_URL}/api/v1/scoring/agent/data_ingest/execute",
                json={"company_info": SAMPLE_COMPANY["company_info"]},
                timeout=30.0
            )
            if response.status_code == 200:
                print("✅ Data ingestion agent working")
            else:
                print(f"❌ Data ingestion agent failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Agent test error: {e}")


async def test_all_endpoints():
    """Run all tests."""
    print("🚀 Starting SME Scoring Backend API Tests\n")
    print("=" * 50)
    
    # Check if server is running
    health_ok = await test_health_check()
    if not health_ok:
        print("\n❌ Server is not running or unhealthy. Please start the server first.")
        print("   Run: uvicorn app.main:app --reload")
        return
    
    # Test scoring
    scoring_result = await test_scoring_endpoint()
    
    # Test simulation
    await test_simulation_endpoint()
    
    # Test Q&A with scoring result
    await test_qa_endpoint(scoring_result)
    
    # Test individual agents
    await test_agent_endpoints()
    
    print("\n" + "=" * 50)
    print("🎉 API testing completed!")
    print("\n📚 Try these URLs in your browser:")
    print(f"   • API Docs: {BASE_URL}/docs")
    print(f"   • Health Check: {BASE_URL}/api/v1/health")
    print(f"   • Demo Info: {BASE_URL}/api/v1/demo")


def test_sync():
    """Synchronous wrapper for running tests."""
    try:
        asyncio.run(test_all_endpoints())
    except KeyboardInterrupt:
        print("\n\n⏹️  Tests interrupted by user")
    except Exception as e:
        print(f"\n❌ Test runner error: {e}")


if __name__ == "__main__":
    test_sync()
