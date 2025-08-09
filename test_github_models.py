#!/usr/bin/env python3
"""
Test script for GitHub Models API connectivity.
This script tests the connection to GitHub Models using different LLM providers.
"""

import asyncio
import os
import sys
from pathlib import Path
from datetime import datetime

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def print_separator(title=""):
    """Print a visual separator."""
    print("=" * 60)
    if title:
        print(f" {title} ".center(60))
        print("=" * 60)
    else:
        print()

def test_environment_variables():
    """Test if environment variables are properly set."""
    print_separator("ENVIRONMENT VARIABLES TEST")
    
    required_vars = {
        "GITHUB_TOKEN": os.getenv("GITHUB_TOKEN"),
        "GITHUB_MODELS_ENDPOINT": os.getenv("GITHUB_MODELS_ENDPOINT"),
        "LLM_MODEL": os.getenv("LLM_MODEL"),
        "DEMO_MODE": os.getenv("DEMO_MODE"),
    }
    
    print("Environment Variables Status:")
    all_good = True
    
    for var_name, var_value in required_vars.items():
        if var_value:
            if var_name == "GITHUB_TOKEN":
                # Don't print the full token for security
                display_value = f"{var_value[:8]}..." if len(var_value) > 8 else "SET"
            else:
                display_value = var_value
            print(f"✅ {var_name}: {display_value}")
        else:
            print(f"❌ {var_name}: NOT SET")
            all_good = False
    
    print(f"\nEnvironment Status: {'✅ READY' if all_good else '❌ INCOMPLETE'}")
    return all_good

def test_langchain_openai_import():
    """Test if langchain-openai can be imported."""
    print_separator("LANGCHAIN IMPORT TEST")
    
    try:
        from langchain_openai import ChatOpenAI
        print("✅ langchain-openai imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Failed to import langchain-openai: {e}")
        print("\n💡 To fix this, run:")
        print("   pip install langchain-openai")
        return False
    except Exception as e:
        print(f"❌ Unexpected error importing langchain-openai: {e}")
        return False

async def test_github_models_connection():
    """Test direct connection to GitHub Models."""
    print_separator("GITHUB MODELS CONNECTION TEST")
    
    github_token = os.getenv("GITHUB_TOKEN")
    github_endpoint = os.getenv("GITHUB_MODELS_ENDPOINT", "https://models.inference.ai.azure.com")
    model_name = os.getenv("LLM_MODEL", "gpt-4o")
    
    if not github_token or github_token == "your-github-token-here":
        print("❌ GitHub token not configured")
        print("\n💡 To get a GitHub token:")
        print("   1. Go to https://github.com/settings/tokens")
        print("   2. Generate a new token with 'models' scope")
        print("   3. Set GITHUB_TOKEN in your .env file")
        return False
    
    try:
        from langchain_openai import ChatOpenAI
        
        print(f"🔄 Testing connection to {github_endpoint}")
        print(f"🔄 Using model: {model_name}")
        print(f"🔄 Token: {github_token[:8]}...")
        
        # Create ChatOpenAI instance
        llm = ChatOpenAI(
            model=model_name,
            api_key=github_token,
            base_url=github_endpoint,
            temperature=0.1,
            max_tokens=100,
            timeout=30
        )
        
        # Test with a simple prompt
        test_prompt = "Hello! Can you respond with 'GitHub Models connection successful'?"
        print(f"🔄 Sending test prompt: {test_prompt}")
        
        response = await llm.apredict(test_prompt)
        
        print("✅ GitHub Models connection successful!")
        print(f"📝 Response: {response}")
        return True
        
    except Exception as e:
        print(f"❌ GitHub Models connection failed: {e}")
        print(f"🔍 Error type: {type(e).__name__}")
        
        # Provide specific troubleshooting
        error_str = str(e).lower()
        if "authentication" in error_str or "401" in error_str:
            print("\n💡 Authentication Error - Check your GitHub token:")
            print("   - Ensure token has 'models' scope")
            print("   - Verify token is not expired")
            print("   - Check if GitHub Models is available in your region")
        elif "timeout" in error_str:
            print("\n💡 Timeout Error - Network issue:")
            print("   - Check internet connection")
            print("   - Try again in a few moments")
        elif "404" in error_str:
            print("\n💡 Model Not Found:")
            print(f"   - Model '{model_name}' may not be available")
            print("   - Try 'gpt-4o-mini' or 'gpt-3.5-turbo'")
        
        return False

async def test_openai_fallback():
    """Test OpenAI as fallback option."""
    print_separator("OPENAI FALLBACK TEST")
    
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if not openai_key or openai_key == "your-openai-api-key-here":
        print("ℹ️  OpenAI API key not configured (this is optional)")
        print("   GitHub Models is the preferred option")
        return False
    
    try:
        from langchain_openai import ChatOpenAI
        
        print(f"🔄 Testing OpenAI connection...")
        print(f"🔄 Key: {openai_key[:8]}...")
        
        llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            api_key=openai_key,
            temperature=0.1,
            max_tokens=100,
            timeout=30
        )
        
        response = await llm.apredict("Respond with 'OpenAI connection successful'")
        
        print("✅ OpenAI connection successful!")
        print(f"📝 Response: {response}")
        return True
        
    except Exception as e:
        print(f"❌ OpenAI connection failed: {e}")
        return False

def test_demo_mode():
    """Test demo mode functionality."""
    print_separator("DEMO MODE TEST")
    
    demo_mode = os.getenv("DEMO_MODE", "true").lower() == "true"
    
    if demo_mode:
        print("✅ Demo mode is ENABLED")
        print("   - System will work without API keys")
        print("   - Realistic responses will be generated locally")
        print("   - Perfect for development and testing")
    else:
        print("ℹ️  Demo mode is DISABLED")
        print("   - System requires valid API keys")
        print("   - Real LLM responses will be used")
    
    return True

async def test_sme_scoring_integration():
    """Test integration with SME Scoring system."""
    print_separator("SME SCORING INTEGRATION TEST")
    
    try:
        # Import SME scoring components
        from app.core.config import settings
        from app.services.llm_service import llm_service
        
        print("✅ SME Scoring modules imported successfully")
        print(f"📋 Active LLM Provider: {llm_service.provider}")
        print(f"📋 Demo Mode: {llm_service.is_demo_mode()}")
        
        # Test basic LLM functionality
        test_prompt = "Analyze the financial health of a technology startup"
        response = await llm_service.generate_response(test_prompt)
        
        print("✅ LLM Service working correctly")
        print(f"📝 Sample response length: {len(response)} characters")
        
        return True
        
    except Exception as e:
        print(f"❌ SME Scoring integration failed: {e}")
        return False

async def main():
    """Run all tests."""
    print_separator("GitHub Models Connectivity Test Suite")
    print(f"🕐 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Run tests
    test_results = []
    
    # 1. Environment variables
    test_results.append(("Environment Variables", test_environment_variables()))
    
    # 2. LangChain import
    test_results.append(("LangChain Import", test_langchain_openai_import()))
    
    # 3. Demo mode
    test_results.append(("Demo Mode", test_demo_mode()))
    
    # 4. GitHub Models connection (only if imports work)
    if test_results[1][1]:  # If LangChain imported successfully
        test_results.append(("GitHub Models", await test_github_models_connection()))
        test_results.append(("OpenAI Fallback", await test_openai_fallback()))
    
    # 5. SME Scoring integration
    test_results.append(("SME Integration", await test_sme_scoring_integration()))
    
    # Summary
    print_separator("TEST RESULTS SUMMARY")
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print()
    print(f"📊 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready.")
    elif any(name == "Demo Mode" and result for name, result in test_results):
        print("⚠️  Some tests failed, but demo mode is available.")
        print("   You can run the system without API keys.")
    else:
        print("🔧 System needs configuration to work properly.")
    
    print_separator()
    print("💡 Next Steps:")
    
    if not any(name == "GitHub Models" and result for name, result in test_results):
        print("   1. Configure GitHub token in .env file")
        print("   2. Ensure GitHub Models access in your region")
    
    print("   3. Run the SME Scoring backend: ./start.bat")
    print("   4. Test with Postman collection")
    print("   5. Check http://localhost:8000/docs for API documentation")

if __name__ == "__main__":
    asyncio.run(main())
