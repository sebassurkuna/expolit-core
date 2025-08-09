#!/usr/bin/env python3
"""
Test script specifically for GitHub Models connection.
"""

import os
import sys
import asyncio
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

async def test_github_models_direct():
    """Test GitHub Models directly with real API call."""
    print("🔍 Testing GitHub Models Direct Connection...")
    
    try:
        from app.core.config import settings
        
        # Check if we have a real GitHub token
        if not settings.github_token or settings.github_token.startswith("your-github-token-here"):
            print("⚠️  No real GitHub token found in .env - skipping direct test")
            return False
        
        print(f"✅ GitHub Token found: {settings.github_token[:10]}...")
        print(f"✅ Endpoint: {settings.github_models_endpoint}")
        print(f"✅ Model: {settings.llm_model}")
        
        # Import LangChain
        from langchain_openai import ChatOpenAI
        from langchain.schema import HumanMessage
        
        # Create LLM instance
        llm = ChatOpenAI(
            model=settings.llm_model,
            api_key=settings.github_token,
            base_url=settings.github_models_endpoint,
            temperature=0.1,
            max_tokens=100
        )
        
        print("✅ LLM instance created successfully")
        
        # Test simple completion
        test_prompt = "Say 'Hello from GitHub Models API' and nothing else."
        print(f"📤 Sending test prompt: {test_prompt}")
        
        response = await llm.apredict(test_prompt)
        
        print(f"✅ GitHub Models API call successful!")
        print(f"📥 Response: {response}")
        print(f"📊 Response length: {len(response)} characters")
        
        return True
        
    except Exception as e:
        print(f"❌ GitHub Models connection failed: {e}")
        import traceback
        print("📋 Full error traceback:")
        traceback.print_exc()
        return False

async def test_github_models_chat():
    """Test GitHub Models with chat format."""
    print("\n🔍 Testing GitHub Models Chat Format...")
    
    try:
        from app.core.config import settings
        from langchain_openai import ChatOpenAI
        from langchain.schema import HumanMessage, SystemMessage
        
        if not settings.github_token or settings.github_token.startswith("your-github-token-here"):
            print("⚠️  No real GitHub token - skipping chat test")
            return False
        
        # Create chat LLM
        chat_llm = ChatOpenAI(
            model=settings.llm_model,
            api_key=settings.github_token,
            base_url=settings.github_models_endpoint,
            temperature=0.1,
            max_tokens=150
        )
        
        # Create messages
        messages = [
            SystemMessage(content="You are a helpful assistant for SME financial analysis."),
            HumanMessage(content="What is the most important financial ratio for small businesses?")
        ]
        
        print("📤 Sending chat messages...")
        response = await chat_llm.apredict_messages(messages)
        
        print(f"✅ Chat completion successful!")
        print(f"📥 Response: {response.content}")
        
        return True
        
    except Exception as e:
        print(f"❌ Chat test failed: {e}")
        return False

async def test_llm_service_with_github():
    """Test our LLM service configured for GitHub Models."""
    print("\n🔍 Testing LLM Service with GitHub Models...")
    
    try:
        # Temporarily override demo mode to test GitHub
        from app.core.config import settings
        
        if not settings.github_token or settings.github_token.startswith("your-github-token-here"):
            print("⚠️  No real GitHub token - skipping LLM service test")
            return False
        
        # Create a temporary GitHub LLM service
        from app.services.llm_service import LLMService
        
        # Override the provider temporarily
        original_provider = settings.active_llm_provider
        original_demo = settings.demo_mode
        
        # Force GitHub provider
        settings.demo_mode = False
        
        # Create new service instance
        github_service = LLMService()
        
        if github_service.is_demo_mode():
            print("⚠️  Service still in demo mode - check token configuration")
            return False
        
        print(f"✅ LLM Service created with provider: {github_service.provider}")
        
        # Test response generation
        test_prompt = "Explain the importance of cash flow analysis for SMEs in one sentence."
        response = await github_service.generate_response(test_prompt)
        
        print(f"✅ LLM Service response generated!")
        print(f"📥 Response: {response}")
        
        # Restore original settings
        settings.demo_mode = original_demo
        
        return True
        
    except Exception as e:
        print(f"❌ LLM Service test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run GitHub Models tests."""
    print("🚀 GitHub Models Connection Test")
    print("=" * 50)
    
    async def run_tests():
        tests = [
            ("Direct GitHub Models API", test_github_models_direct),
            ("GitHub Models Chat Format", test_github_models_chat),
            ("LLM Service with GitHub", test_llm_service_with_github),
        ]
        
        results = []
        
        for test_name, test_func in tests:
            print(f"\n🧪 {test_name}")
            print("-" * 30)
            try:
                result = await test_func()
                results.append((test_name, result))
            except Exception as e:
                print(f"❌ {test_name} failed with exception: {e}")
                results.append((test_name, False))
        
        return results
    
    # Run tests
    results = asyncio.run(run_tests())
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 GitHub Models Test Results:")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed > 0:
        print("🎉 GitHub Models is working!")
    else:
        print("⚠️  GitHub Models connection issues. Check:")
        print("  - GitHub token is valid and has Models access")
        print("  - Network connectivity")
        print("  - API endpoint is correct")
        
    return passed > 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
