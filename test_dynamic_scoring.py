#!/usr/bin/env python3
"""
Test para verificar que el scoring dinámico funciona correctamente.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

# Test data 1: Empresa con finanzas MUY BUENAS
good_company = {
    "company_info": {
        "name": "TechCorp Pro",
        "industry": "tecnologia",
        "years_in_business": 8,
        "employees": 50,
        "location": "Quito",
        "legal_structure": "SA"
    },
    "financial_data": {
        "revenue": 2000000,  # $2M revenue 
        "expenses": 1200000,  # $1.2M expenses = 40% profit margin
        "assets": 1500000,   # $1.5M assets
        "liabilities": 300000,  # $300K liabilities = 20% debt ratio
        "cash_flow": 800000,  # $800K positive cash flow
        "payment_history_score": 95  # Excellent payment history
    }
}

# Test data 2: Empresa con finanzas MALAS
bad_company = {
    "company_info": {
        "name": "Struggling Corp",
        "industry": "retail",
        "years_in_business": 2,
        "employees": 5,
        "location": "Guayaquil",
        "legal_structure": "LLC"
    },
    "financial_data": {
        "revenue": 100000,   # $100K revenue
        "expenses": 150000,  # $150K expenses = NEGATIVE margin
        "assets": 50000,     # $50K assets
        "liabilities": 80000,  # $80K liabilities = 160% debt ratio (VERY BAD)
        "cash_flow": -20000,  # Negative cash flow
        "payment_history_score": 45  # Poor payment history
    }
}

def test_scoring_endpoint():
    """Test que el endpoint de scoring produce scores diferentes para datos diferentes."""
    
    print("🧪 TESTING DYNAMIC SCORING")
    print("=" * 50)
    
    try:
        # Test 1: Empresa con buenas finanzas
        print("\n📊 Test 1: Empresa con BUENAS finanzas")
        print(f"Revenue: ${good_company['financial_data']['revenue']:,}")
        print(f"Profit Margin: {((good_company['financial_data']['revenue'] - good_company['financial_data']['expenses']) / good_company['financial_data']['revenue']) * 100:.1f}%")
        print(f"Debt Ratio: {(good_company['financial_data']['liabilities'] / good_company['financial_data']['assets']) * 100:.1f}%")
        
        response1 = requests.post(f"{BASE_URL}/api/v1/scoring/score", json=good_company, timeout=30)
        
        if response1.status_code == 200:
            result1 = response1.json()
            score1 = result1['score']
            risk1 = result1['risk_level']
            print(f"✅ Score: {score1}, Risk: {risk1}")
        else:
            print(f"❌ Error: {response1.status_code} - {response1.text}")
            return
        
        time.sleep(2)  # Evitar rate limits
        
        # Test 2: Empresa con malas finanzas
        print("\n📊 Test 2: Empresa con MALAS finanzas")
        print(f"Revenue: ${bad_company['financial_data']['revenue']:,}")
        print(f"Profit Margin: {((bad_company['financial_data']['revenue'] - bad_company['financial_data']['expenses']) / bad_company['financial_data']['revenue']) * 100:.1f}%")
        print(f"Debt Ratio: {(bad_company['financial_data']['liabilities'] / bad_company['financial_data']['assets']) * 100:.1f}%")
        
        response2 = requests.post(f"{BASE_URL}/api/v1/scoring/score", json=bad_company, timeout=30)
        
        if response2.status_code == 200:
            result2 = response2.json()
            score2 = result2['score']
            risk2 = result2['risk_level']
            print(f"✅ Score: {score2}, Risk: {risk2}")
        else:
            print(f"❌ Error: {response2.status_code} - {response2.text}")
            return
        
        # Análisis de resultados
        print("\n📈 ANALYSIS")
        print("=" * 30)
        print(f"Good Company Score: {score1}")
        print(f"Bad Company Score:  {score2}")
        print(f"Score Difference:   {abs(score1 - score2):.1f}")
        
        if score1 > score2:
            print("✅ SUCCESS: Good company has higher score than bad company!")
            print("🎯 Dynamic scoring is working correctly!")
        elif score1 == score2:
            print("❌ FAIL: Both companies have the same score")
            print("🔧 This indicates the scoring is NOT dynamic")
        else:
            print("❌ UNEXPECTED: Bad company has higher score than good company")
            print("🔧 This indicates there's a logic error")
            
        print(f"\nRisk Levels: {risk1} vs {risk2}")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection error: {e}")
        print("💡 Make sure the server is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    test_scoring_endpoint()
