#!/usr/bin/env python3
"""
Quick test to verify the RAG citation fix works.

This simulates the exact scenario from the user's screenshot:
- Query about "General approval of foreign tertiary vocational education"
- RAG service should now include citations in the answer

Run:
    cd backend
    source venv/bin/activate
    python test_fix.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.services.rag import rag_service
from app.schemas.query import CitationResponse


def test_rag_with_challenging_query():
    """Test RAG with strict legal document style prompting"""

    print("\n" + "="*60)
    print("Testing RAG Fix: Strict Legal Document Style")
    print("="*60)
    print("\nExpected behavior:")
    print("- Concise, factual answers")
    print("- Direct quotes or close paraphrasing")
    print("- Citations after every sentence")
    print("- No interpretations or extra context")
    print("="*60)

    # Create mock citations similar to what was found
    mock_citations = [
        CitationResponse(
            paragraph_id="test-para-001-approval",
            content="Rangering av søkere som ikke kan poengberegnes. Information about general approval procedures for foreign educational qualifications.",
            source="LOVDATA",
            section_reference="§ 17 (paragraph 1)",
            document_title="Test Regulation on Tertiary Education",
            relevance_score=0.85
        ),
        CitationResponse(
            paragraph_id="test-para-002-vocational",
            content="Foreign tertiary vocational education credentials must be evaluated for equivalence with Norwegian standards.",
            source="NOKUT",
            section_reference="§ 3 first paragraph",
            document_title="Test Vocational Education Regulation",
            relevance_score=0.80
        ),
        CitationResponse(
            paragraph_id="test-para-003-approval-process",
            content="The approval process for foreign educational credentials involves assessment by NOKUT.",
            source="NOKUT",
            section_reference="§ 5 second paragraph",
            document_title="Test Recognition Regulation",
            relevance_score=0.75
        )
    ]

    query = "what is the General approval of foreign tertiary vocational education"

    print(f"\n📝 Query: '{query}'")
    print(f"📚 Citations available: {len(mock_citations)}")
    print("\n" + "-"*60)

    try:
        print("🤖 Generating RAG answer with updated prompt...\n")

        result = rag_service.generate_rag_answer(
            query=query,
            citations=mock_citations,
            query_language="en"
        )

        print("✅ SUCCESS! RAG answer generated with citations.\n")
        print("="*60)
        print("ANSWER:")
        print("="*60)
        print(result.answer)
        print("\n" + "="*60)
        print("METADATA:")
        print("="*60)
        print(f"  ✓ Grounded: {result.is_grounded}")
        print(f"  ✓ Confidence: {result.confidence_score:.2%}")
        print(f"  ✓ Citations used: {len(result.citations_used)}")
        print(f"  ✓ Validation errors: {len(result.citation_validation_errors)}")

        if result.citations_used:
            print(f"\n  📌 Citation references found:")
            for cite in result.citations_used:
                print(f"     - [{cite.paragraph_id}]")

        if result.citation_validation_errors:
            print(f"\n  ⚠️  Validation warnings:")
            for error in result.citation_validation_errors:
                print(f"     - {error.error_type}: {error.details}")

        print("\n" + "="*60)

        if result.is_grounded and len(result.citations_used) > 0:
            print("✅ TEST PASSED!")
            print("   The answer includes proper citations and should now display in the UI.")
        elif len(result.citations_used) > 0:
            print("⚠️  TEST PARTIALLY PASSED")
            print("   Citations are included but quality is low.")
            print("   The answer should display but with warnings.")
        else:
            print("❌ TEST FAILED")
            print("   No citations were included in the answer.")

        return result.is_grounded

    except ValueError as e:
        print(f"\n❌ TEST FAILED - Answer was rejected!")
        print(f"   Error: {e}")
        print("\n   This means the fix didn't work - the AI still won't include citations.")
        print("   You may need to:")
        print("   1. Check Azure OpenAI model settings")
        print("   2. Try a different temperature value")
        print("   3. Use a more recent GPT-4 model")
        return False
    except Exception as e:
        print(f"\n❌ TEST FAILED - Unexpected error!")
        print(f"   Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\n🔧 Testing the RAG Citation Fix")
    print("This test verifies that the AI now includes citations in its answers.")

    success = test_rag_with_challenging_query()

    print("\n" + "="*60)
    if success:
        print("✅ FIX VERIFIED!")
        print("\nNext steps:")
        print("1. Restart your backend: uvicorn app.main:app --reload")
        print("2. Try the same query in your UI")
        print("3. You should now see the AI-generated answer!")
    else:
        print("❌ FIX NEEDS MORE WORK")
        print("\nThe AI is still not including citations.")
        print("Check the output above for clues.")
    print("="*60 + "\n")
