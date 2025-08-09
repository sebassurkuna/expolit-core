#!/usr/bin/env python3

import requests
import json

# URL del endpoint de scoring
url = "http://localhost:8000/api/v1/scoring/score"

# Datos de empresa EXCELENTE
excellent_company = {
    "name": "TechStart Ecuador EXCELLENT",
    "ruc": "1234567890001",
    "industry": "technology",
    "years_in_business": 10,
    "employee_count": 25,
    "location": "Quito",
    "website": "www.techstart.com.ec",
    "social_media": {
        "facebook": "facebook.com/techstart",
        "instagram": "@techstart"
    },
    "financial_data": {
        "revenue": 1000000,      # $1M revenue
        "expenses": 600000,      # $600k expenses = 40% profit margin
        "assets": 1500000,       # $1.5M assets
        "liabilities": 375000,   # $375k liabilities = 25% debt ratio
        "cash_flow": 400000,
        "payment_history_score": 95
    },
    "digital_reputation": {
        "online_reviews_count": 150,
        "average_rating": 4.8,
        "social_media_followers": 2000,
        "web_presence_score": 95.0,
        "sentiment_score": 0.85
    }
}

# Datos de empresa TERRIBLE
terrible_company = {
    "name": "FailCorp TERRIBLE",
    "ruc": "9876543210001",
    "industry": "retail",
    "years_in_business": 1,
    "employee_count": 2,
    "location": "Machala",
    "website": "www.failcorp.com.ec",
    "social_media": {
        "facebook": "facebook.com/failcorp",
        "instagram": "@failcorp"
    },
    "financial_data": {
        "revenue": 100000,       # $100k revenue
        "expenses": 160000,      # $160k expenses = -60% profit margin (LOSSES!)
        "assets": 50000,         # $50k assets
        "liabilities": 83500,    # $83.5k liabilities = 167% debt ratio (TERRIBLE!)
        "cash_flow": -60000,     # Negative cash flow
        "payment_history_score": 30  # Very bad payment history
    },
    "digital_reputation": {
        "online_reviews_count": 5,
        "average_rating": 1.5,
        "social_media_followers": 10,
        "web_presence_score": 20.0,
        "sentiment_score": 0.15
    }
}

def test_company(company_data, company_type):
    print(f"\n{'='*50}")
    print(f"🔥 TESTING {company_type.upper()} COMPANY")
    print(f"{'='*50}")
    
    print(f"📊 Company: {company_data['name']}")
    print(f"💰 Revenue: ${company_data['financial_data']['revenue']:,}")
    print(f"💸 Expenses: ${company_data['financial_data']['expenses']:,}")
    
    profit = company_data['financial_data']['revenue'] - company_data['financial_data']['expenses']
    profit_margin = (profit / company_data['financial_data']['revenue']) * 100
    debt_ratio = (company_data['financial_data']['liabilities'] / company_data['financial_data']['assets']) * 100
    
    print(f"📈 Profit: ${profit:,} (Margin: {profit_margin:.1f}%)")
    print(f"🏦 Debt Ratio: {debt_ratio:.1f}%")
    print(f"⭐ Payment Score: {company_data['financial_data']['payment_history_score']}")
    
    try:
        response = requests.post(url, json=company_data, timeout=30)
        print(f"\n📡 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"🎯 SCORE: {result.get('score', 'N/A')}")
            print(f"🚨 RISK LEVEL: {result.get('risk_level', 'N/A')}")
            print(f"🤖 METHOD: {result.get('method', 'N/A')}")
            
            if 'confidence' in result:
                print(f"📊 Confidence: {result['confidence']}")
            
            if 'details' in result:
                print(f"📝 Details: {result['details']}")
                
        else:
            print(f"❌ Error: {response.text}")
            
    except Exception as e:
        print(f"💥 Exception: {e}")

if __name__ == "__main__":
    print("🚀 TESTING SCORING ENDPOINT WITH CONTRASTING DATA")
    print("Looking for detailed logs in the server terminal...")
    
    # Test excellent company
    test_company(excellent_company, "EXCELLENT")
    
    # Wait a moment
    import time
    time.sleep(1)
    
    # Test terrible company  
    test_company(terrible_company, "TERRIBLE")
    
    print(f"\n{'='*50}")
    print("✅ TESTING COMPLETE")
    print("Check the server logs for detailed debugging info!")
    print(f"{'='*50}")
