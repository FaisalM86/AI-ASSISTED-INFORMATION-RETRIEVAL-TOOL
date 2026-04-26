#!/usr/bin/env python3
"""
Azure OpenAI Connection Diagnostic Tool

This script helps diagnose Azure OpenAI deployment issues.
Run this to check if your Azure OpenAI deployments are accessible.
"""

from openai import AzureOpenAI
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_azure_openai():
    """Test Azure OpenAI connection and deployments"""
    
    # Get configuration from environment
    endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
    api_key = os.getenv('AZURE_OPENAI_API_KEY')
    embedding_deployment = os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT')
    chat_deployment = os.getenv('AZURE_OPENAI_CHAT_DEPLOYMENT')
    
    print("=" * 80)
    print("AZURE OPENAI CONNECTION DIAGNOSTIC")
    print("=" * 80)
    print()
    
    print("📋 Configuration:")
    print(f"  Endpoint: {endpoint}")
    print(f"  API Key: {api_key[:10]}...{api_key[-4:] if api_key else 'NOT SET'}")
    print(f"  Embedding Deployment: {embedding_deployment}")
    print(f"  Chat Deployment: {chat_deployment}")
    print()
    
    if not all([endpoint, api_key, embedding_deployment, chat_deployment]):
        print("❌ ERROR: Missing required environment variables!")
        print("   Please check your .env file.")
        return False
    
    # Test different API versions
    api_versions = [
        "2024-02-15-preview",
        "2023-12-01-preview",
        "2023-05-15",
        "2024-02-01"
    ]
    
    print("🔍 Testing API Versions...")
    print()
    
    for api_version in api_versions:
        print(f"Testing API version: {api_version}")
        try:
            client = AzureOpenAI(
                api_key=api_key,
                api_version=api_version,
                azure_endpoint=endpoint
            )
            
            # Test embedding deployment
            print(f"  → Testing embedding deployment '{embedding_deployment}'...")
            try:
                response = client.embeddings.create(
                    input=["test"],
                    model=embedding_deployment
                )
                print(f"    ✅ SUCCESS! Embedding dimensions: {len(response.data[0].embedding)}")
            except Exception as e:
                print(f"    ❌ Primary model '{embedding_deployment}' failed: {str(e)[:100]}...")

            # Test gpt-4o-mini as embedding (User Hypothesis)
            print(f"  → Testing 'gpt-4o-mini' as embedding model...")
            try:
                response = client.embeddings.create(
                    input=["test"],
                    model="gpt-4o-mini"
                )
                print(f"    ✅ SUCCESS! 'gpt-4o-mini' works as embedding! Dimensions: {len(response.data[0].embedding)}")
            except Exception as e:
                print(f"    ❌ 'gpt-4o-mini' failed as embedding: {str(e)[:100]}...")

            # Test text-embedding-ada-002 (Common Alternate)
            print(f"  → Testing 'text-embedding-ada-002' as embedding model...")
            try:
                response = client.embeddings.create(
                    input=["test"],
                    model="text-embedding-ada-002"
                )
                print(f"    ✅ SUCCESS! 'text-embedding-ada-002' works! Dimensions: {len(response.data[0].embedding)}")
            except Exception as e:
                print(f"    ❌ 'text-embedding-ada-002' failed: {str(e)[:100]}...")
            
            # Test chat deployment
            print(f"  → Testing chat deployment '{chat_deployment}'...")
            response = client.chat.completions.create(
                model=chat_deployment,
                messages=[{"role": "user", "content": "Say 'test' only"}],
                max_tokens=5
            )
            print(f"    ✅ SUCCESS! Response: {response.choices[0].message.content}")
            
            print()
            print("=" * 80)
            print(f"✅ WORKING API VERSION FOUND: {api_version}")
            print("=" * 80)
            return True
            
        except Exception as e:
            error_msg = str(e)
            print(f"    ❌ Failed: {error_msg[:100]}...")
            print()
    
    print("=" * 80)
    print("❌ ALL API VERSIONS FAILED")
    print("=" * 80)
    print()
    print("🔧 TROUBLESHOOTING STEPS:")
    print()
    print("1. Check Azure Portal:")
    print("   → Go to https://portal.azure.com")
    print("   → Navigate to your Azure OpenAI resource")
    print("   → Click 'Model deployments' or 'Deployments'")
    print("   → Verify the deployment names match exactly")
    print()
    print("2. Common Issues:")
    print("   → Deployment name mismatch (case-sensitive)")
    print("   → Deployment was deleted or not created")
    print("   → Wrong endpoint URL")
    print("   → API key expired or incorrect")
    print("   → Resource in different region")
    print()
    print("3. Alternative Endpoint Formats to Try:")
    print(f"   → https://openai-uni-rag.openai.azure.com/")
    print(f"   → https://swedencentral.api.cognitive.microsoft.com/")
    print()
    print("4. Check Deployment Status:")
    print("   → Deployments can take 5-10 minutes to become active")
    print("   → Check if deployment shows 'Succeeded' status in portal")
    print()
    
    return False


if __name__ == "__main__":
    success = test_azure_openai()
    exit(0 if success else 1)

