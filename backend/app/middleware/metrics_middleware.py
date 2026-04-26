"""
Middleware to automatically track query metrics
"""
import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from ..services.metrics import metrics_service

logger = logging.getLogger(__name__)


class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware to track API request metrics"""
    
    async def dispatch(self, request: Request, call_next):
        # Only track query endpoint
        if request.url.path != "/api/query/ask":
            return await call_next(request)
        
        # Start timing
        start_time = time.time()
        
        # Get request body for logging
        body = None
        if request.method == "POST":
            try:
                body = await request.json()
                # Re-create request with body
                request._body = None
            except:
                pass
        
        # Process request
        response = await call_next(request)
        
        # Calculate total time
        total_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Log metrics if this was a query request
        if body and response.status_code == 200:
            try:
                # We'll need to parse the response to get detailed metrics
                # For now, log basic info
                metrics = {
                    "query": body.get("query"),
                    "language": body.get("language"),
                    "top_k": body.get("top_k", 5),
                    "use_hybrid": body.get("use_hybrid", True),
                    "generate_answer": body.get("generate_answer", False),
                    "total_time": total_time,
                    "status_code": response.status_code,
                }
                
                # Note: We can't easily read the response body here without consuming it
                # So we'll add more detailed logging in the router itself
                
            except Exception as e:
                logger.error(f"Failed to log metrics in middleware: {e}")
        
        return response

