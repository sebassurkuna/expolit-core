#!/usr/bin/env python3
"""
Test script to verify .env configuration and GitHub Models connection.
"""

import os
import sys
import asyncio
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

def test_env_loading():
    """Test if .env file is loaded correctly."""
    print("🔍 Testing .env file loading...")
    
    # Try to load .env file manually
    env_path = Path(__file__).parent / ".env"
    
    if not env_path.exists():
        print("❌ .env file not found!")
        return False
    
    print(f"✅ .env file found at: {env_path}")
    
    # Read and parse .env file
    env_vars = {}
    try:
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
    except Exception as e:
        print(f"❌ Error reading .env file: {e}")
        return False
    
    print(f"📋 Found {len(env_vars)} environment variables in .env")
    
    # Check important variables
    important_vars = ['DEMO_MODE', 'GITHUB_TOKEN', 'LLM_MODEL']
    for var in important_vars:
        if var in env_vars:
            value = env_vars[var]
            if var == 'GITHUB_TOKEN':
                # Mask token for security
                display_value = value[:10] + "..." if len(value) > 10 else "***"
            else:
                display_value = value
            print(f"  ✅ {var}: {display_value}")
        else:
            print(f"  ⚠️  {var}: Not found")
    
    return True

def test_config_loading():
    """Test if our app config loads correctly."""
    print("\n🔍 Testing app configuration loading...")
    
    try:
        from app.core.config import settings
        print(f"✅ Configuration loaded successfully")
        print(f"  📋 Demo Mode: {settings.demo_mode}")
        print(f"  📋 LLM Provider: {settings.active_llm_provider}")
        print(f"  📋 LLM Model: {settings.llm_model}")
        print(f"  📋 Has LLM Credentials: {settings.has_llm_credentials}")
        return True
    except Exception as e:
        print(f"❌ Error loading app configuration: {e}")
        return False

async def test_llm_service():
    """Test LLM service initialization."""
    print("\n🔍 Testing LLM service...")
    
    try:
        from app.services.llm_service import llm_service
        print(f"✅ LLM Service initialized")
        print(f"  📋 Provider: {llm_service.provider}")
        print(f"  📋 Demo Mode: {llm_service.is_demo_mode()}")
        
        # Test a simple response
        test_prompt = "What is financial analysis?"
        response = await llm_service.generate_response(test_prompt)
        print(f"  📋 Test Response Length: {len(response)} characters")
        print(f"  📋 Response Preview: {response[:100]}...")
        
        return True
    except Exception as e:
        print(f"❌ Error testing LLM service: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_github_models_connection():
    """Test actual GitHub Models connection if credentials are available."""
    print("\n🔍 Testing GitHub Models connection...")
    
    try:
        from app.core.config import settings
        
        if not settings.github_token or settings.github_token == "your-github-token-here":
            print("⚠️  GitHub token not configured - skipping real API test")
            return True
        
        # Try to initialize GitHub Models LLM
        from langchain_openai import ChatOpenAI
        
        llm = ChatOpenAI(
            model=settings.llm_model,
            api_key=settings.github_token,
            base_url=settings.github_models_endpoint,
            temperature=0.1,
            max_tokens=100
        )
        
        # Test simple completion
        test_messages = [{"role": "user", "content": "Say 'Hello from GitHub Models'"}]
        response = await llm.apredict("Say 'Hello from GitHub Models'")
        
        print(f"✅ GitHub Models connection successful!")
        print(f"  📋 Response: {response}")
        
        return True
        
    except Exception as e:
        print(f"❌ GitHub Models connection failed: {e}")
        print("  💡 This might be normal if using demo mode")
        return False

def main():
    """Run all tests."""
    print("🚀 SME Scoring - Environment Configuration Test")
    print("=" * 50)
    
    tests = [
        ("Environment File Loading", test_env_loading),
        ("App Configuration Loading", test_config_loading),
    ]
    
    async_tests = [
        ("LLM Service", test_llm_service),
        ("GitHub Models Connection", test_github_models_connection),
    ]
    
    results = []
    
    # Run synchronous tests
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Run asynchronous tests
    async def run_async_tests():
        for test_name, test_func in async_tests:
            try:
                result = await test_func()
                results.append((test_name, result))
            except Exception as e:
                print(f"❌ {test_name} failed with exception: {e}")
                results.append((test_name, False))
    
    # Run async tests
    asyncio.run(run_async_tests())
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Configuration is working correctly.")
    else:
        print("⚠️  Some tests failed. Check configuration above.")
        
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
