#!/usr/bin/env python3
"""
Test para debuggear por qué el scoring da siempre la misma salida
"""

import requests
import json

BASE_URL = "http://localhost:8000"

# Test data 1: Empresa con finanzas EXCELENTES
excellent_company = {
    "company_info": {
        "name": "Excellent Corp",
        "industry": "technology",
        "years_in_business": 10,
        "employee_count": 100,  # ✅ Corregido: employee_count no employees
        "location": "Quito"
    },
    "financial_data": {
        "revenue": 1000000,    # $1M
        "expenses": 600000,    # 40% profit margin
        "assets": 800000,      # $800K
        "liabilities": 200000, # 25% debt ratio  
        "cash_flow": 400000,   # Positive
        "payment_history_score": 95
    },
    "requested_amount": 100000
}

# Test data 2: Empresa con finanzas TERRIBLES
terrible_company = {
    "company_info": {
        "name": "Terrible Corp",
        "industry": "retail",
        "years_in_business": 1,
        "employee_count": 3,    # ✅ Corregido: employee_count no employees
        "location": "Guayaquil"
    },
    "financial_data": {
        "revenue": 50000,      # $50K
        "expenses": 80000,     # NEGATIVE profit margin (-60%)
        "assets": 30000,       # $30K
        "liabilities": 50000,  # 167% debt ratio (HORRIBLE)
        "cash_flow": -20000,   # Negative cash flow
        "payment_history_score": 30
    },
    "requested_amount": 25000
}

def debug_scoring():
    """Debug por qué el scoring da siempre la misma salida."""
    
    print("🔍 DEBUGGING DYNAMIC SCORING")
    print("=" * 60)
    
    try:
        # Test 1: Empresa excelente
        print("\n📊 TEST 1: EMPRESA EXCELENTE")
        print(f"Revenue: ${excellent_company['financial_data']['revenue']:,}")
        print(f"Expenses: ${excellent_company['financial_data']['expenses']:,}")
        profit_margin = (excellent_company['financial_data']['revenue'] - excellent_company['financial_data']['expenses']) / excellent_company['financial_data']['revenue']
        debt_ratio = excellent_company['financial_data']['liabilities'] / excellent_company['financial_data']['assets']
        print(f"Profit Margin: {profit_margin*100:.1f}%")
        print(f"Debt Ratio: {debt_ratio*100:.1f}%")
        print(f"Years in Business: {excellent_company['company_info']['years_in_business']}")
        print(f"Payment History: {excellent_company['financial_data']['payment_history_score']}")
        
        response1 = requests.post(f"{BASE_URL}/api/v1/scoring/score", 
                                json=excellent_company, 
                                timeout=30)
        
        if response1.status_code == 200:
            result1 = response1.json()
            print(f"✅ Score: {result1['score']}")
            print(f"✅ Risk Level: {result1['risk_level']}")
            print(f"✅ Confidence: {result1.get('confidence', 'N/A')}")
            print(f"✅ Factors: {result1.get('factors', {})}")
        else:
            print(f"❌ Error: {response1.status_code} - {response1.text}")
            return
        
        print(f"\n" + "="*60)
        
        # Test 2: Empresa terrible
        print("\n📊 TEST 2: EMPRESA TERRIBLE")
        print(f"Revenue: ${terrible_company['financial_data']['revenue']:,}")
        print(f"Expenses: ${terrible_company['financial_data']['expenses']:,}")
        profit_margin2 = (terrible_company['financial_data']['revenue'] - terrible_company['financial_data']['expenses']) / terrible_company['financial_data']['revenue']
        debt_ratio2 = terrible_company['financial_data']['liabilities'] / terrible_company['financial_data']['assets']
        print(f"Profit Margin: {profit_margin2*100:.1f}%")
        print(f"Debt Ratio: {debt_ratio2*100:.1f}%")
        print(f"Years in Business: {terrible_company['company_info']['years_in_business']}")
        print(f"Payment History: {terrible_company['financial_data']['payment_history_score']}")
        
        response2 = requests.post(f"{BASE_URL}/api/v1/scoring/score", 
                                json=terrible_company, 
                                timeout=30)
        
        if response2.status_code == 200:
            result2 = response2.json()
            print(f"✅ Score: {result2['score']}")
            print(f"✅ Risk Level: {result2['risk_level']}")
            print(f"✅ Confidence: {result2.get('confidence', 'N/A')}")
            print(f"✅ Factors: {result2.get('factors', {})}")
        else:
            print(f"❌ Error: {response2.status_code} - {response2.text}")
            return
            
        # Análisis de resultados
        print(f"\n" + "="*60)
        print("\n🔍 ANALYSIS:")
        print(f"Excellent Company Score: {result1['score']}")
        print(f"Terrible Company Score:  {result2['score']}")
        print(f"Score Difference:        {abs(result1['score'] - result2['score']):.1f}")
        
        if abs(result1['score'] - result2['score']) < 5:
            print("❌ PROBLEM: Scores are almost identical!")
            print("🔧 This indicates the scoring is NOT truly dynamic")
            print("💡 Possible causes:")
            print("   - Cache is returning same results")
            print("   - Fallback logic has bugs")
            print("   - Default values are being used")
        else:
            print("✅ SUCCESS: Scores are different as expected")
            
        print(f"\nRisk Levels: {result1['risk_level']} vs {result2['risk_level']}")
        
        # También probar endpoint demo para comparar
        print(f"\n" + "="*40)
        print("🎭 TESTING DEMO ENDPOINT:")
        
        response3 = requests.post(f"{BASE_URL}/api/v1/scoring/score/demo", 
                                json=excellent_company, 
                                timeout=10)
        
        if response3.status_code == 200:
            result3 = response3.json()
            print(f"Demo Score (Excellent): {result3['score']}")
        
        response4 = requests.post(f"{BASE_URL}/api/v1/scoring/score/demo", 
                                json=terrible_company, 
                                timeout=10)
        
        if response4.status_code == 200:
            result4 = response4.json()
            print(f"Demo Score (Terrible):  {result4['score']}")
            print(f"Demo Score Difference:  {abs(result3['score'] - result4['score']):.1f}")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection error: {e}")
        print("💡 Make sure the server is running")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    debug_scoring()
