#!/usr/bin/env python3
"""
Test script to verify the fallback scoring function works correctly
after fixing the confidence validation error.
"""

import asyncio
from app.models.schemas import ScoringRequest, CompanyInfo, FinancialData
from app.api.scoring_routes import _generate_fallback_fast_score

async def test_fallback_scoring():
    """Test that the fallback fast score works without validation errors."""
    
    # Create test request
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
    
    try:
        # Test the fallback function
        result = await _generate_fallback_fast_score(test_request, "test-run-123")
        
        print("✅ Fallback scoring test PASSED!")
        print(f"   Score: {result.score}")
        print(f"   Risk Level: {result.risk_level}")
        print(f"   Confidence: {result.confidence} (should be 0.75)")
        print(f"   Recommended Amount: ${result.recommended_credit_amount:,.2f}")
        
        # Verify confidence is valid
        assert 0 <= result.confidence <= 1, f"Confidence should be 0-1, got {result.confidence}"
        print("✅ Confidence validation PASSED!")
        
        return True
        
    except Exception as e:
        print(f"❌ Fallback scoring test FAILED: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing fallback scoring function...")
    success = asyncio.run(test_fallback_scoring())
    
    if success:
        print("\n🎉 All tests PASSED! The fallback scoring is now working correctly.")
        print("💡 You can now restart the server and test the fast scoring endpoint.")
    else:
        print("\n💥 Tests FAILED! There are still issues to fix.")
