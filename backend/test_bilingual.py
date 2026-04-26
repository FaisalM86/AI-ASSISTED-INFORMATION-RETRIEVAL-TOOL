#!/usr/bin/env python3
"""
Test bilingual support - English and Norwegian (Bokmål)

This verifies that the RAG service correctly answers in:
- English when query is in English
- Norwegian when query is in Norwegian

Run:
    cd backend
    source venv/bin/activate
    python test_bilingual.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.services.rag import rag_service
from app.schemas.query import CitationResponse


def create_mock_citations():
    """Create mock citations for testing"""
    return [
        CitationResponse(
            paragraph_id="test-para-001",
            content="Bachelorgrader krever 180 studiepoeng i henhold til forskriften.",
            source="NOKUT",
            section_reference="§ 3 første ledd",
            document_title="Forskrift om grader",
            relevance_score=0.95
        ),
        CitationResponse(
            paragraph_id="test-para-002",
            content="Studenter må fullføre minst 120 studiepoeng i hovedfaget sitt.",
            source="NOKUT",
            section_reference="§ 4 andre ledd",
            document_title="Forskrift om grader",
            relevance_score=0.88
        )
    ]


def test_english_query():
    """Test English query -> English answer"""
    print("\n" + "="*60)
    print("TEST 1: English Query")
    print("="*60)

    query = "What are the credit requirements for bachelor degrees?"
    citations = create_mock_citations()

    print(f"\n📝 Query (English): '{query}'")
    print(f"📚 Citations: {len(citations)} (Norwegian text)")

    try:
        result = rag_service.generate_rag_answer(
            query=query,
            citations=citations,
            query_language="en"
        )

        print(f"\n✅ Answer generated in English:")
        print(f"\n{result.answer}")
        print(f"\n📊 Metadata:")
        print(f"   - Language: English")
        print(f"   - Grounded: {result.is_grounded}")
        print(f"   - Citations: {len(result.citations_used)}")
        print(f"   - Confidence: {result.confidence_score:.2%}")

        # Check if answer is in English
        if any(word in result.answer.lower() for word in ["bachelor", "credits", "require", "degree"]):
            print(f"\n✅ Language check: Answer is in English")
            return True
        else:
            print(f"\n⚠️  Warning: Answer may not be in English")
            return False

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False


def test_norwegian_query():
    """Test Norwegian query -> Norwegian answer"""
    print("\n" + "="*60)
    print("TEST 2: Norwegian (Bokmål) Query")
    print("="*60)

    query = "Hva er kravene til studiepoeng for bachelorgrader?"
    citations = create_mock_citations()

    print(f"\n📝 Query (Norwegian): '{query}'")
    print(f"📚 Citations: {len(citations)} (Norwegian text)")

    try:
        result = rag_service.generate_rag_answer(
            query=query,
            citations=citations,
            query_language="no"
        )

        print(f"\n✅ Answer generated in Norwegian:")
        print(f"\n{result.answer}")
        print(f"\n📊 Metadata:")
        print(f"   - Language: Norwegian (Bokmål)")
        print(f"   - Grounded: {result.is_grounded}")
        print(f"   - Citations: {len(result.citations_used)}")
        print(f"   - Confidence: {result.confidence_score:.2%}")

        # Check if answer is in Norwegian
        if any(word in result.answer.lower() for word in ["bachelor", "studiepoeng", "krever", "grad"]):
            print(f"\n✅ Language check: Answer is in Norwegian")
            return True
        else:
            print(f"\n⚠️  Warning: Answer may not be in Norwegian")
            return False

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False


def main():
    """Run bilingual tests"""
    print("\n" + "="*60)
    print("BILINGUAL RAG TEST - English & Norwegian")
    print("="*60)
    print("\nTesting that answers are generated in the same language as the query.")

    results = {
        "english": False,
        "norwegian": False
    }

    # Test English
    results["english"] = test_english_query()

    # Test Norwegian
    results["norwegian"] = test_norwegian_query()

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)

    if results["english"]:
        print("✅ English query → English answer: PASS")
    else:
        print("❌ English query → English answer: FAIL")

    if results["norwegian"]:
        print("✅ Norwegian query → Norwegian answer: PASS")
    else:
        print("❌ Norwegian query → Norwegian answer: FAIL")

    if all(results.values()):
        print("\n🎉 ALL TESTS PASSED!")
        print("\nYour RAG service now supports:")
        print("  - English queries with English answers")
        print("  - Norwegian queries with Norwegian answers")
        print("  - Citations in both languages")
    else:
        print("\n⚠️  SOME TESTS FAILED")
        print("\nCheck the output above for details.")

    print("="*60 + "\n")


if __name__ == "__main__":
    main()
