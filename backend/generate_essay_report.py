"""
Generate a comprehensive evaluation report for university essay
"""
import asyncio
import json
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

from app.services.metrics import metrics_service
from get_dataset_stats import get_dataset_statistics
from app.config import settings


async def generate_report():
    """Generate comprehensive evaluation report"""
    
    print("\n" + "="*80)
    print("NORWEGIAN EDUCATIONAL REGULATIONS RAG SYSTEM - EVALUATION REPORT")
    print("="*80 + "\n")
    
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Report for: University Essay Evaluation\n")
    
    # Get dataset statistics
    print("="*80)
    print("DATASET STATISTICS")
    print("="*80 + "\n")

    dataset_stats = await get_dataset_statistics()

    if dataset_stats:
        print(f"Number of Lovdata documents indexed: {dataset_stats['documents']['lovdata']}")
        print(f"Number of NOKUT documents indexed: {dataset_stats['documents']['nokut']}")
        print(f"Total documents: {dataset_stats['documents']['total']}")
        print(f"\nApproximate total number of chunks: {dataset_stats['chunks']['total']}")
        print(f"Indexed chunks: {dataset_stats['chunks']['indexed']} ({dataset_stats['chunks']['indexing_percentage']:.1f}%)")
        print(f"\nAverage chunk size: {dataset_stats['chunk_size']['average_characters']} characters")
        print(f"Chunk size range: {dataset_stats['chunk_size']['min_characters']} - {dataset_stats['chunk_size']['max_characters']} characters")
    else:
        print("⚠️  Database not accessible - using configuration values instead\n")
        print("Number of Lovdata documents indexed: N/A (database not accessible)")
        print("Number of NOKUT documents indexed: N/A (database not accessible)")
        print("Total documents: N/A (database not accessible)")
        print("\nNote: Upload documents via admin panel and ensure database is accessible")
        print("to get actual dataset statistics.")
        dataset_stats = {
            "documents": {"total": 0, "lovdata": 0, "nokut": 0, "by_status": {}},
            "chunks": {"total": 0, "indexed": 0, "not_indexed": 0, "indexing_percentage": 0},
            "chunk_size": {"average_characters": 0, "min_characters": 0, "max_characters": 0}
        }
    
    # Get retrieval configuration
    print("\n" + "="*80)
    print("RETRIEVAL CONFIGURATION")
    print("="*80 + "\n")
    
    print(f"Top-K value (default): {settings.QUERY_DEFAULT_TOP_K}")
    print(f"Top-K value (maximum): {settings.QUERY_MAX_TOP_K}")
    print(f"Embedding model name: {settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT}")
    print(f"Embedding dimensions: {settings.AZURE_SEARCH_VECTOR_DIMENSIONS}")
    print(f"LLM model name: {settings.AZURE_OPENAI_CHAT_DEPLOYMENT}")
    print(f"Temperature used: {settings.RAG_TEMPERATURE}")
    print(f"Max tokens per answer: {settings.RAG_MAX_TOKENS}")
    print(f"Hybrid search enabled by default: {settings.RETRIEVAL_USE_HYBRID_DEFAULT}")
    print(f"Deduplication enabled: {settings.RETRIEVAL_DEDUPLICATION_ENABLED}")
    
    # Get query metrics
    print("\n" + "="*80)
    print("RESULTS METRICS")
    print("="*80 + "\n")
    
    query_stats = metrics_service.calculate_statistics()
    
    if query_stats.get("total_queries", 0) == 0:
        print("⚠️  No queries logged yet. Run some test queries to generate metrics.")
        print("\nTo generate metrics:")
        print("  1. Start the backend server")
        print("  2. Run test queries using the frontend or API")
        print("  3. Run this script again to see the results")
    else:
        print(f"Total queries processed: {query_stats['total_queries']}")
        print(f"Successful queries: {query_stats['successful_queries']}")
        print(f"Failed queries: {query_stats['failed_queries']}")
        print(f"Failed queries percentage: {query_stats['failed_percentage']:.2f}%")
        
        print(f"\nAverage response time: {query_stats['response_time']['average_ms']:.2f} ms")
        print(f"Min response time: {query_stats['response_time']['min_ms']:.2f} ms")
        print(f"Max response time: {query_stats['response_time']['max_ms']:.2f} ms")
        
        print(f"\nRAG Answer Metrics:")
        print(f"  Total RAG queries: {query_stats['rag_metrics']['total_rag_queries']}")
        print(f"  Grounded answers: {query_stats['rag_metrics']['grounded_answers']}")
        print(f"  Grounding rate: {query_stats['rag_metrics']['grounding_rate']:.2f}%")
        print(f"  Average confidence: {query_stats['rag_metrics']['average_confidence']:.3f}")
        print(f"  Average citations per answer: {query_stats['rag_metrics']['average_citations_per_answer']:.2f}")
        
        print(f"\nSearch Mode Usage:")
        print(f"  Hybrid search queries: {query_stats['search_modes']['hybrid_search_count']}")
        print(f"  Semantic-only queries: {query_stats['search_modes']['semantic_search_count']}")
        print(f"  Hybrid search percentage: {query_stats['search_modes']['hybrid_percentage']:.2f}%")
        
        print(f"\nRetrieval Quality:")
        print(f"  Average results returned: {query_stats['retrieval_metrics']['average_results_returned']:.2f}")
        print(f"  Average top relevance score: {query_stats['retrieval_metrics']['average_top_relevance_score']:.3f}")
    
    # Observations
    print("\n" + "="*80)
    print("OBSERVATIONS")
    print("="*80 + "\n")
    
    if query_stats.get("total_queries", 0) > 0:
        hybrid_count = query_stats['search_modes']['hybrid_search_count']
        semantic_count = query_stats['search_modes']['semantic_search_count']
        
        if hybrid_count > 0 and semantic_count > 0:
            print("✓ Both hybrid and semantic search modes were tested")
            print(f"  Hybrid search was used {query_stats['search_modes']['hybrid_percentage']:.1f}% of the time")
        elif hybrid_count > 0:
            print("✓ Hybrid search (semantic + keyword) was used for all queries")
        else:
            print("✓ Semantic-only search was used for all queries")
        
        grounding_rate = query_stats['rag_metrics']['grounding_rate']
        if grounding_rate >= 80:
            print(f"\n✓ High grounding rate ({grounding_rate:.1f}%) - minimal hallucinations")
        elif grounding_rate >= 50:
            print(f"\n⚠ Moderate grounding rate ({grounding_rate:.1f}%) - some hallucinations may occur")
        else:
            print(f"\n⚠ Low grounding rate ({grounding_rate:.1f}%) - hallucinations detected")
        
        avg_time = query_stats['response_time']['average_ms']
        if avg_time < 2000:
            print(f"\n✓ Good response time ({avg_time:.0f}ms average) - no latency issues")
        elif avg_time < 5000:
            print(f"\n⚠ Moderate response time ({avg_time:.0f}ms average) - acceptable latency")
        else:
            print(f"\n⚠ High response time ({avg_time:.0f}ms average) - latency issues detected")
    else:
        print("⚠️  No query data available for observations")
        print("\nExpected observations based on system design:")
        print("  - Hybrid search combines semantic and keyword matching")
        print("  - Citation validation prevents hallucinations")
        print("  - Response time depends on query complexity and document count")
    
    print("\n" + "="*80)
    print("END OF REPORT")
    print("="*80 + "\n")
    
    # Save report to file
    report_data = {
        "generated_at": datetime.now().isoformat(),
        "dataset": dataset_stats,
        "configuration": {
            "top_k_default": settings.QUERY_DEFAULT_TOP_K,
            "top_k_max": settings.QUERY_MAX_TOP_K,
            "embedding_model": settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
            "embedding_dimensions": settings.AZURE_SEARCH_VECTOR_DIMENSIONS,
            "llm_model": settings.AZURE_OPENAI_CHAT_DEPLOYMENT,
            "temperature": settings.RAG_TEMPERATURE,
            "max_tokens": settings.RAG_MAX_TOKENS,
        },
        "metrics": query_stats,
    }
    
    with open("evaluation_report.json", "w") as f:
        json.dump(report_data, f, indent=2)
    
    print("📄 Report saved to: evaluation_report.json\n")


if __name__ == "__main__":
    asyncio.run(generate_report())

