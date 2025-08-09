#!/usr/bin/env python3
"""
Quick test for GitHub Models API connectivity.
Simple script to verify GitHub Models access.
"""

import os
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def quick_test():
    """Quick test of GitHub Models."""
    print("🚀 Quick GitHub Models Test")
    print("-" * 40)
    
    # Check environment
    github_token = os.getenv("GITHUB_TOKEN")
    endpoint = os.getenv("GITHUB_MODELS_ENDPOINT", "https://models.inference.ai.azure.com")
    model = os.getenv("LLM_MODEL", "gpt-4o")
    
    print(f"Token: {github_token[:8] + '...' if github_token else 'NOT SET'}")
    print(f"Endpoint: {endpoint}")
    print(f"Model: {model}")
    print()
    
    if not github_token or github_token == "your-github-token-here":
        print("❌ Please set GITHUB_TOKEN in your .env file")
        print()
        print("To get a GitHub token:")
        print("1. Go to https://github.com/settings/tokens")
        print("2. Click 'Generate new token (classic)'")
        print("3. Select 'models' scope")
        print("4. Copy token to .env file")
        return
    
    try:
        from langchain_openai import ChatOpenAI
        
        print("🔄 Testing connection...")
        
        llm = ChatOpenAI(
            model=model,
            api_key=github_token,
            base_url=endpoint,
            temperature=0.1,
            max_tokens=50,
            timeout=30
        )
        
        response = await llm.apredict("Say 'Hello from GitHub Models!'")
        
        print("✅ SUCCESS!")
        print(f"Response: {response}")
        
    except ImportError:
        print("❌ Missing langchain-openai")
        print("Run: pip install langchain-openai")
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        
        if "401" in str(e) or "authentication" in str(e).lower():
            print("\n💡 This looks like an authentication error.")
            print("   Check your GitHub token and permissions.")

if __name__ == "__main__":
    asyncio.run(quick_test())
