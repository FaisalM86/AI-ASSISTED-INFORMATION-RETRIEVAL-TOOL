"""
Run test queries to generate evaluation metrics
"""
import requests
import time
import json

# Test queries in Norwegian and English
TEST_QUERIES = [
    # Norwegian queries
    {
        "query": "Hva er kravene til bachelorgrad?",
        "language": "no",
        "top_k": 5,
        "use_hybrid": True,
        "generate_answer": True,
    },
    {
        "query": "Hvor mange studiepoeng kreves for en mastergrad?",
        "language": "no",
        "top_k": 5,
        "use_hybrid": True,
        "generate_answer": True,
    },
    {
        "query": "Hva sier § 3 om studiepoeng?",
        "language": "no",
        "top_k": 3,
        "use_hybrid": True,
        "generate_answer": False,
    },
    # English queries
    {
        "query": "What are the requirements for a bachelor's degree?",
        "language": "en",
        "top_k": 5,
        "use_hybrid": True,
        "generate_answer": True,
    },
    {
        "query": "How many credits are required for a master's degree?",
        "language": "en",
        "top_k": 5,
        "use_hybrid": True,
        "generate_answer": True,
    },
    # Semantic-only search
    {
        "query": "What are the credit requirements?",
        "top_k": 5,
        "use_hybrid": False,  # Semantic only
        "generate_answer": False,
    },
    # Different top_k values
    {
        "query": "Hva er kravene til PhD?",
        "top_k": 3,
        "use_hybrid": True,
        "generate_answer": True,
    },
    {
        "query": "Examination regulations",
        "top_k": 10,
        "use_hybrid": True,
        "generate_answer": False,
    },
]


def run_test_queries(base_url="http://localhost:8000"):
    """Run test queries against the API"""
    
    print("\n" + "="*80)
    print("RUNNING TEST QUERIES")
    print("="*80 + "\n")
    
    results = []
    
    for i, query_data in enumerate(TEST_QUERIES, 1):
        print(f"\n[{i}/{len(TEST_QUERIES)}] Testing query: '{query_data['query']}'")
        print(f"    Parameters: top_k={query_data['top_k']}, hybrid={query_data['use_hybrid']}, "
              f"generate_answer={query_data['generate_answer']}")
        
        try:
            start_time = time.time()
            response = requests.post(
                f"{base_url}/api/query/ask",
                json=query_data,
                timeout=30
            )
            elapsed_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                print(f"    ✓ Success ({elapsed_time:.0f}ms)")
                print(f"      - Language detected: {data.get('query_language_detected')}")
                print(f"      - Results returned: {data.get('total_results')}")
                
                if data.get('rag_answer'):
                    rag = data['rag_answer']
                    print(f"      - RAG answer: grounded={rag.get('is_grounded')}, "
                          f"confidence={rag.get('confidence_score', 0):.2f}, "
                          f"citations={len(rag.get('citations_used', []))}")
                
                results.append({
                    "query": query_data['query'],
                    "success": True,
                    "response_time_ms": elapsed_time,
                    "results_count": data.get('total_results'),
                    "rag_generated": data.get('rag_answer') is not None,
                })
            else:
                print(f"    ✗ Failed: {response.status_code}")
                print(f"      Error: {response.text}")
                results.append({
                    "query": query_data['query'],
                    "success": False,
                    "error": response.text,
                })
        
        except requests.exceptions.ConnectionError:
            print(f"    ✗ Connection Error: Is the backend running at {base_url}?")
            results.append({
                "query": query_data['query'],
                "success": False,
                "error": "Connection refused",
            })
        except Exception as e:
            print(f"    ✗ Error: {str(e)}")
            results.append({
                "query": query_data['query'],
                "success": False,
                "error": str(e),
            })
        
        # Small delay between queries
        time.sleep(0.5)
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80 + "\n")
    
    successful = [r for r in results if r.get('success')]
    failed = [r for r in results if not r.get('success')]
    
    print(f"Total queries: {len(results)}")
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(failed)}")
    
    if successful:
        avg_time = sum(r['response_time_ms'] for r in successful) / len(successful)
        print(f"\nAverage response time: {avg_time:.0f}ms")
        
        rag_count = sum(1 for r in successful if r.get('rag_generated'))
        print(f"RAG answers generated: {rag_count}/{len(successful)}")
    
    print("\n" + "="*80)
    print("\n✓ Test queries complete! Metrics have been logged.")
    print("  Run 'python generate_essay_report.py' to see the full evaluation report.\n")
    
    return results


if __name__ == "__main__":
    import sys
    
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    
    print(f"\nTesting against: {base_url}")
    print("Make sure the backend is running!\n")
    
    run_test_queries(base_url)

