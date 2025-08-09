#!/usr/bin/env python3
"""
Test específico para verificar el mapeo de score a risk_level
"""

import requests
import json

BASE_URL = "http://localhost:8000"

# Test data: Empresa con finanzas excelentes que debería dar score alto
excellent_company = {
    "company_info": {
        "name": "Excellent Corp",
        "industry": "technology",
        "years_in_business": 10,
        "employees": 50,
        "location": "Quito",
        "legal_structure": "SA"
    },
    "financial_data": {
        "revenue": 1000000,  # $1M revenue
        "expenses": 600000,  # $600K expenses = 40% profit margin
        "assets": 800000,   # $800K assets
        "liabilities": 200000,  # $200K liabilities = 25% debt ratio
        "cash_flow": 400000,  # $400K positive cash flow
        "payment_history_score": 95  # Excellent payment history
    },
    "digital_reputation": {
        "online_reviews_count": 100,
        "average_rating": 4.5,
        "social_media_followers": 5000,
        "web_presence_score": 90,
        "sentiment_score": 0.9
    },
    "requested_amount": 100000
}

def test_risk_level_mapping():
    """Test que verifica el mapeo correcto de score a risk_level."""
    
    print("🧪 TESTING RISK LEVEL MAPPING")
    print("=" * 50)
    
    try:
        # Hacer request al endpoint principal
        print("\n📊 Testing main scoring endpoint:")
        response = requests.post(f"{BASE_URL}/api/v1/scoring/score", 
                               json=excellent_company, 
                               timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            score = result['score']
            risk_level = result['risk_level']
            
            print(f"Score: {score}")
            print(f"Risk Level: {risk_level}")
            print(f"Confidence: {result.get('confidence', 'N/A')}")
            print(f"Recommended Amount: ${result.get('recommended_credit_amount', 'N/A'):,}")
            
            # Verificar lógica
            expected_risk = "low" if score >= 70 else "medium" if score >= 40 else "high"
            
            print(f"\n🔍 ANALYSIS:")
            print(f"Expected risk level for score {score}: {expected_risk}")
            print(f"Actual risk level: {risk_level}")
            
            if risk_level == expected_risk:
                print("✅ CORRECT: Risk level mapping is working properly!")
            else:
                print(f"❌ ERROR: Risk level should be '{expected_risk}' but got '{risk_level}'")
                print("🔧 This indicates a bug in the risk level logic")
                
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text}")
            
        # Test también el endpoint demo para comparar
        print(f"\n📊 Testing demo endpoint for comparison:")
        response2 = requests.post(f"{BASE_URL}/api/v1/scoring/score/demo", 
                                json=excellent_company, 
                                timeout=30)
        
        if response2.status_code == 200:
            result2 = response2.json()
            score2 = result2['score']
            risk_level2 = result2['risk_level']
            
            print(f"Demo Score: {score2}")
            print(f"Demo Risk Level: {risk_level2}")
            
            expected_risk2 = "low" if score2 >= 70 else "medium" if score2 >= 40 else "high"
            print(f"Expected demo risk level for score {score2}: {expected_risk2}")
            
            if risk_level2 == expected_risk2:
                print("✅ Demo endpoint risk mapping is correct!")
            else:
                print(f"❌ Demo endpoint has wrong risk mapping!")
                
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    test_risk_level_mapping()
