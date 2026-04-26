#!/usr/bin/env python3
"""
RAG Diagnosis Script

This script tests the complete RAG pipeline to identify where the issue is.
Run this script to diagnose why AI answers are not being generated.

Usage:
    cd backend
    source venv/bin/activate  # or .\venv\Scripts\activate on Windows
    python test_rag_diagnosis.py
"""

import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

def test_environment():
    """Test 1: Verify environment variables"""
    print("\n" + "="*60)
    print("TEST 1: Environment Variables")
    print("="*60)

    required_vars = [
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_CHAT_DEPLOYMENT",
        "AZURE_OPENAI_EMBEDDING_DEPLOYMENT"
    ]

    missing = []
    for var in required_vars:
        value = os.getenv(var)
        if value:
            # Mask sensitive values
            if "KEY" in var:
                display = f"{value[:10]}...{value[-4:]}"
            else:
                display = value
            print(f"✅ {var}: {display}")
        else:
            print(f"❌ {var}: NOT SET")
            missing.append(var)

    if missing:
        print(f"\n❌ Missing environment variables: {', '.join(missing)}")
        return False
    else:
        print("\n✅ All environment variables are set")
        return True


def test_azure_openai_connection():
    """Test 2: Test Azure OpenAI API connection"""
    print("\n" + "="*60)
    print("TEST 2: Azure OpenAI Connection")
    print("="*60)

    try:
        from openai import AzureOpenAI
        from app.config import settings

        print(f"Endpoint: {settings.AZURE_OPENAI_ENDPOINT}")
        print(f"Chat Deployment: {settings.AZURE_OPENAI_CHAT_DEPLOYMENT}")
        print(f"API Version: 2024-08-01-preview")
        print("\nTesting connection...")

        client = AzureOpenAI(
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version="2024-08-01-preview",
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT
        )

        response = client.chat.completions.create(
            model=settings.AZURE_OPENAI_CHAT_DEPLOYMENT,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'Test successful' and cite [test_id_123]"}
            ],
            temperature=0.7,
            max_tokens=50
        )

        answer = response.choices[0].message.content
        print(f"\n✅ Connection successful!")
        print(f"Response: {answer}")
        print(f"Tokens: {response.usage.total_tokens}")

        # Check if citation format is working
        if "[test_id_123]" in answer or "test_id_123" in answer:
            print("✅ Citation format is working!")
        else:
            print("⚠️  Warning: AI did not include the citation [test_id_123]")
            print("   This could be why citations are not appearing in RAG answers.")

        return True

    except Exception as e:
        print(f"\n❌ Connection failed: {e}")
        return False


def test_rag_service():
    """Test 3: Test RAG Service with mock data"""
    print("\n" + "="*60)
    print("TEST 3: RAG Service")
    print("="*60)

    try:
        from app.services.rag import rag_service
        from app.schemas.query import CitationResponse

        # Create mock citations
        mock_citations = [
            CitationResponse(
                paragraph_id="test-para-123",
                content="Bachelor's degree programs require a minimum of 180 credits according to Norwegian regulations.",
                source="NOKUT",
                section_reference="§ 3 first paragraph",
                document_title="Test Regulation",
                relevance_score=0.95
            ),
            CitationResponse(
                paragraph_id="test-para-456",
                content="Students must complete at least 120 credits in their major field of study.",
                source="NOKUT",
                section_reference="§ 4 second paragraph",
                document_title="Test Regulation",
                relevance_score=0.88
            )
        ]

        print(f"Testing RAG generation with {len(mock_citations)} mock citations...")

        result = rag_service.generate_rag_answer(
            query="What are the credit requirements for bachelor degrees?",
            citations=mock_citations,
            query_language="en"
        )

        print(f"\n✅ RAG answer generated successfully!")
        print(f"\nAnswer preview: {result.answer[:200]}...")
        print(f"\nMetadata:")
        print(f"  - Grounded: {result.is_grounded}")
        print(f"  - Confidence: {result.confidence_score:.2%}")
        print(f"  - Citations used: {len(result.citations_used)}")
        print(f"  - Validation errors: {len(result.citation_validation_errors)}")

        if result.citations_used:
            print(f"\n✅ Citations extracted and validated:")
            for cite in result.citations_used:
                print(f"  - {cite.paragraph_id} (confidence: {cite.confidence:.2f})")
        else:
            print(f"\n⚠️  Warning: No citations were extracted from the answer!")
            print(f"    The AI might not be following the citation format.")

        if result.citation_validation_errors:
            print(f"\n⚠️  Validation errors:")
            for error in result.citation_validation_errors:
                print(f"  - {error.error_type}: {error.details}")

        return result.is_grounded

    except ValueError as e:
        print(f"\n❌ RAG service rejected the answer: {e}")
        print("\nThis is likely the issue! The AI is generating answers without proper citations.")
        return False
    except Exception as e:
        print(f"\n❌ RAG service failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_full_query():
    """Test 4: Test full query endpoint (requires running database)"""
    print("\n" + "="*60)
    print("TEST 4: Full Query Endpoint")
    print("="*60)

    try:
        import requests

        print("Testing full query endpoint at http://localhost:8000...")
        print("(Make sure backend is running: uvicorn app.main:app --reload)")

        response = requests.post(
            "http://localhost:8000/api/query/ask",
            json={
                "query": "What are the requirements for bachelor degrees?",
                "language": "en",
                "top_k": 5,
                "generate_answer": True
            },
            timeout=30
        )

        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ Query endpoint returned successfully!")
            print(f"\nResponse summary:")
            print(f"  - Citations: {len(data.get('citations', []))}")
            print(f"  - RAG answer present: {data.get('rag_answer') is not None}")

            if data.get('rag_answer'):
                rag = data['rag_answer']
                print(f"\nRAG Answer:")
                print(f"  - Grounded: {rag.get('is_grounded')}")
                print(f"  - Confidence: {rag.get('confidence_score', 0):.2%}")
                print(f"  - Citations used: {len(rag.get('citations_used', []))}")
                print(f"  - Answer preview: {rag.get('answer', '')[:150]}...")
                return True
            else:
                print(f"\n❌ RAG answer is NULL!")
                print(f"   This means the answer was generated but rejected.")
                print(f"   Check backend logs for the reason.")
                return False
        else:
            print(f"\n❌ Query endpoint failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False

    except requests.exceptions.ConnectionError:
        print(f"\n⚠️  Could not connect to backend.")
        print(f"   Make sure the backend is running: uvicorn app.main:app --reload")
        return None
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False


def main():
    """Run all diagnostic tests"""
    print("\n" + "="*60)
    print("RAG DIAGNOSTIC SCRIPT")
    print("="*60)
    print("\nThis script will test the RAG pipeline step by step.")
    print("Look for ❌ (failures) and ⚠️  (warnings) in the output.")

    results = {
        "environment": False,
        "azure_connection": False,
        "rag_service": False,
        "full_query": None
    }

    # Test 1: Environment
    results["environment"] = test_environment()

    if not results["environment"]:
        print("\n" + "="*60)
        print("❌ DIAGNOSIS: Environment variables not configured")
        print("="*60)
        print("\nFix: Create a .env file in the backend directory with:")
        print("  AZURE_OPENAI_API_KEY=your_key")
        print("  AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/")
        print("  AZURE_OPENAI_CHAT_DEPLOYMENT=your-deployment-name")
        print("  AZURE_OPENAI_EMBEDDING_DEPLOYMENT=your-embedding-deployment")
        return

    # Test 2: Azure OpenAI
    results["azure_connection"] = test_azure_openai_connection()

    if not results["azure_connection"]:
        print("\n" + "="*60)
        print("❌ DIAGNOSIS: Azure OpenAI connection failed")
        print("="*60)
        print("\nPossible fixes:")
        print("  1. Check your API key is correct")
        print("  2. Verify endpoint URL format")
        print("  3. Ensure deployment name matches Azure portal")
        print("  4. Check if you have access to the resource")
        return

    # Test 3: RAG Service
    results["rag_service"] = test_rag_service()

    if not results["rag_service"]:
        print("\n" + "="*60)
        print("❌ DIAGNOSIS: RAG service not generating valid answers")
        print("="*60)
        print("\nThis is likely your issue!")
        print("\nThe AI is either:")
        print("  1. Not including citations in [paragraph_id] format")
        print("  2. Using invalid paragraph IDs that don't match sources")
        print("  3. Not following the citation instructions in the prompt")
        print("\nSolutions:")
        print("  1. Check the prompt in backend/app/services/rag.py line 76-98")
        print("  2. Try adjusting the model temperature (lower = more consistent)")
        print("  3. Verify the citation extraction pattern at line 179")
        return

    # Test 4: Full query
    results["full_query"] = test_full_query()

    # Final summary
    print("\n" + "="*60)
    print("DIAGNOSIS SUMMARY")
    print("="*60)

    if all(v for v in results.values() if v is not None):
        print("\n✅ ALL TESTS PASSED!")
        print("\nIf you're still not seeing answers in the frontend:")
        print("  1. Check browser console (F12) for JavaScript errors")
        print("  2. Verify frontend is calling the correct API endpoint")
        print("  3. Check that frontend types match backend response")
        print("  4. Try clearing browser cache and reloading")
    else:
        print("\n❌ SOME TESTS FAILED")
        print("\nFollow the fix suggestions above for the failed tests.")
        print("\nStill stuck? Check:")
        print("  - Backend logs when submitting a query")
        print("  - Browser console (F12) for API response")
        print("  - TROUBLESHOOTING_NO_ANSWER.md for detailed debugging")


if __name__ == "__main__":
    main()
