"""
Logging middleware for FastAPI to add correlation IDs and request tracking.
"""
import time
import uuid
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logging import (
    get_correlation_id,
    log_request_end,
    log_request_start,
    set_correlation_id,
)


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to add correlation IDs and log requests."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate or extract correlation ID
        correlation_id = request.headers.get('x-correlation-id') or str(uuid.uuid4())
        set_correlation_id(correlation_id)
        
        # Add correlation ID to request state for access in endpoints
        request.state.correlation_id = correlation_id
        
        # Log request start
        start_time = time.time()
        log_request_start(request, correlation_id)
        
        try:
            # Process request
            response = await call_next(request)
            
            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000
            
            # Add correlation ID to response headers
            response.headers['x-correlation-id'] = correlation_id
            
            # Log request completion
            log_request_end(request, correlation_id, duration_ms, response.status_code)
            
            return response
            
        except Exception as e:
            # Calculate duration for failed requests
            duration_ms = (time.time() - start_time) * 1000
            
            # Log error
            from app.core.logging import log_error
            log_error(e, {
                'request_method': request.method,
                'request_path': str(request.url.path),
                'duration_ms': duration_ms
            }, correlation_id)
            
            # Re-raise the exception
            raise