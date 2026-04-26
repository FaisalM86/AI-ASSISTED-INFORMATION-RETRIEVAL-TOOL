"""
Metrics Service for tracking query performance and evaluation data
"""
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from uuid import uuid4

logger = logging.getLogger(__name__)

class MetricsService:
    """Service for logging and tracking system metrics"""
    
    def __init__(self, log_file: str = "metrics_log.jsonl"):
        self.log_file = Path(__file__).parent.parent.parent / log_file
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
    
    def log_query(self, metrics: Dict[str, Any]) -> None:
        """
        Log a query with all its metrics
        
        Args:
            metrics: Dictionary containing query metrics
        """
        try:
            # Add timestamp and unique ID
            metrics["timestamp"] = datetime.utcnow().isoformat()
            metrics["query_id"] = str(uuid4())
            
            # Append to JSONL file
            with open(self.log_file, "a") as f:
                f.write(json.dumps(metrics) + "\n")
            
            logger.info(f"Logged query metrics: {metrics.get('query_id')}")
        except Exception as e:
            logger.error(f"Failed to log metrics: {e}")
    
    def get_all_metrics(self) -> List[Dict[str, Any]]:
        """Load all logged metrics"""
        if not self.log_file.exists():
            return []
        
        metrics = []
        with open(self.log_file, "r") as f:
            for line in f:
                try:
                    metrics.append(json.loads(line.strip()))
                except json.JSONDecodeError:
                    continue
        return metrics
    
    def calculate_statistics(self) -> Dict[str, Any]:
        """Calculate aggregate statistics from logged metrics"""
        metrics = self.get_all_metrics()
        
        if not metrics:
            return {
                "total_queries": 0,
                "message": "No metrics logged yet"
            }
        
        # Filter successful queries
        successful = [m for m in metrics if not m.get("error")]
        failed = [m for m in metrics if m.get("error")]
        
        # Calculate response times
        response_times = [m.get("total_time", 0) for m in successful if m.get("total_time")]
        
        # Calculate citation metrics
        # RAG queries are those that requested answer generation and have grounding data
        rag_queries = [m for m in successful if m.get("generate_answer") and "is_grounded" in m]
        grounded_answers = [m for m in rag_queries if m.get("is_grounded")]
        
        # Calculate search mode usage
        hybrid_queries = [m for m in successful if m.get("use_hybrid")]
        semantic_queries = [m for m in successful if not m.get("use_hybrid")]
        
        stats = {
            "total_queries": len(metrics),
            "successful_queries": len(successful),
            "failed_queries": len(failed),
            "failed_percentage": (len(failed) / len(metrics) * 100) if metrics else 0,
            
            "response_time": {
                "average_ms": sum(response_times) / len(response_times) if response_times else 0,
                "min_ms": min(response_times) if response_times else 0,
                "max_ms": max(response_times) if response_times else 0,
            },
            
            "rag_metrics": {
                "total_rag_queries": len(rag_queries),
                "grounded_answers": len(grounded_answers),
                "grounding_rate": (len(grounded_answers) / len(rag_queries) * 100) if rag_queries else 0,
                "average_confidence": sum(m.get("confidence_score", 0) for m in grounded_answers) / len(grounded_answers) if grounded_answers else 0,
                "average_citations_per_answer": sum(m.get("citations_count", 0) for m in rag_queries) / len(rag_queries) if rag_queries else 0,
            },
            
            "search_modes": {
                "hybrid_search_count": len(hybrid_queries),
                "semantic_search_count": len(semantic_queries),
                "hybrid_percentage": (len(hybrid_queries) / len(successful) * 100) if successful else 0,
            },
            
            "retrieval_metrics": {
                "average_results_returned": sum(m.get("results_count", 0) for m in successful) / len(successful) if successful else 0,
                "average_top_relevance_score": sum(m.get("top_relevance_score", 0) for m in successful) / len(successful) if successful else 0,
            }
        }
        
        return stats
    
    def clear_logs(self) -> None:
        """Clear all logged metrics"""
        if self.log_file.exists():
            self.log_file.unlink()
        logger.info("Metrics log cleared")


# Singleton instance
metrics_service = MetricsService()

