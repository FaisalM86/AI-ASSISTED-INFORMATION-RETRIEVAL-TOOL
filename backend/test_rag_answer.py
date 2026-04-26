#!/usr/bin/env python3
"""Test RAG answer generation to debug citation issues"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.services.query import query_service
from app.services.retrieval import retrieval_service
from app.services.rag import rag_service

# Test query
test_query = "What are the credit requirements for bachelor degrees?"

print("=" * 80)
print("Testing RAG Answer Generation")
print("=" * 80)
print(f"Query: {test_query}")
print()

# Step 1: Process query
print("Step 1: Processing query...")
query_data = query_service.process_query(test_query, language="en")
print(f"  Language: {query_data['language']}")
print(f"  Normalized: {query_data['normalized_query']}")
print(f"  Embedding dimensions: {len(query_data['embedding'])}")
print()

# Step 2: Retrieve citations
print("Step 2: Retrieving citations...")
retrieval_result = retrieval_service.retrieve(
    query_text=query_data["normalized_query"],
    query_embedding=query_data["embedding"],
    top_k=5,
    use_hybrid=True
)
print(f"  Found {retrieval_result.total_results} citations")
for i, citation in enumerate(retrieval_result.citations[:3], 1):
    print(f"  [{i}] {citation.section_reference} (score: {citation.relevance_score:.3f})")
    print(f"      ID: {citation.paragraph_id}")
    print(f"      Content preview: {citation.content[:100]}...")
print()

# Step 3: Generate RAG answer
if retrieval_result.total_results > 0:
    print("Step 3: Generating RAG answer...")
    try:
        rag_answer = rag_service.generate_rag_answer(
            query=test_query,
            citations=retrieval_result.citations,
            query_language=query_data["language"]
        )
        
        print(f"  ✅ Answer generated!")
        print(f"  Grounded: {rag_answer.is_grounded}")
        print(f"  Confidence: {rag_answer.confidence_score:.3f}")
        print(f"  Citations used: {len(rag_answer.citations_used)}")
        print(f"  Validation errors: {len(rag_answer.citation_validation_errors)}")
        print()
        print("Generated Answer:")
        print("-" * 80)
        print(rag_answer.answer)
        print("-" * 80)
        
        if rag_answer.citation_validation_errors:
            print()
            print("Validation Errors:")
            for error in rag_answer.citation_validation_errors:
                print(f"  - {error.error_type}: {error.details}")
        
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
else:
    print("  ❌ No citations found, cannot generate answer")

print()
print("=" * 80)

