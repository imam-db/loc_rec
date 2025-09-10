"""
Structured logging configuration with correlation IDs for request tracking.
"""
import json
import logging
import sys
import uuid
from contextvars import ContextVar
from datetime import datetime
from typing import Any, Dict, Optional

from fastapi import Request
from pythonjsonlogger import jsonlogger

# Context variable to store correlation ID across async calls
correlation_id_var: ContextVar[Optional[str]] = ContextVar('correlation_id', default=None)


class CorrelationIdFilter(logging.Filter):
    """Add correlation ID to log records."""
    
    def filter(self, record: logging.LogRecord) -> bool:
        correlation_id = correlation_id_var.get()
        record.correlation_id = correlation_id or "no-correlation-id"
        return True


class StructuredFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter for structured logging."""
    
    def add_fields(self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]) -> None:
        super().add_fields(log_record, record, message_dict)
        
        # Add standard fields
        log_record['timestamp'] = datetime.utcnow().isoformat()
        log_record['level'] = record.levelname
        log_record['logger'] = record.name
        log_record['module'] = record.module
        log_record['function'] = record.funcName
        log_record['line'] = record.lineno
        
        # Add correlation ID if available
        correlation_id = getattr(record, 'correlation_id', None)
        if correlation_id:
            log_record['correlation_id'] = correlation_id
        
        # Add request context if available
        if hasattr(record, 'request_method'):
            log_record['request'] = {
                'method': record.request_method,
                'path': record.request_path,
                'user_agent': getattr(record, 'user_agent', None),
                'ip': getattr(record, 'client_ip', None)
            }
        
        # Add performance metrics if available
        if hasattr(record, 'duration_ms'):
            log_record['performance'] = {
                'duration_ms': record.duration_ms,
                'db_queries': getattr(record, 'db_queries', None),
                'cache_hits': getattr(record, 'cache_hits', None)
            }


def setup_logging(log_level: str = "INFO") -> None:
    """Configure structured logging for the application."""
    
    # Create formatter
    formatter = StructuredFormatter(
        fmt='%(timestamp)s %(level)s %(logger)s %(correlation_id)s %(message)s'
    )
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(CorrelationIdFilter())
    
    root_logger.addHandler(console_handler)
    
    # Configure specific loggers
    logging.getLogger("uvicorn.access").disabled = True  # We'll handle access logs ourselves
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    
    # Application logger
    app_logger = logging.getLogger("location_intelligence")
    app_logger.setLevel(getattr(logging, log_level.upper()))


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name."""
    return logging.getLogger(name)


def get_correlation_id() -> str:
    """Get current correlation ID or generate a new one."""
    correlation_id = correlation_id_var.get()
    if not correlation_id:
        correlation_id = str(uuid.uuid4())
        correlation_id_var.set(correlation_id)
    return correlation_id


def set_correlation_id(correlation_id: str) -> None:
    """Set correlation ID for current context."""
    correlation_id_var.set(correlation_id)


def log_request_start(request: Request, correlation_id: str) -> None:
    """Log request start with context information."""
    logger = logging.getLogger("location_intelligence.requests")
    
    extra = {
        'correlation_id': correlation_id,
        'request_method': request.method,
        'request_path': str(request.url.path),
        'user_agent': request.headers.get('user-agent'),
        'client_ip': request.client.host if request.client else None
    }
    
    logger.info(f"Request started: {request.method} {request.url.path}", extra=extra)


def log_request_end(request: Request, correlation_id: str, duration_ms: float, status_code: int) -> None:
    """Log request completion with performance metrics."""
    logger = logging.getLogger("location_intelligence.requests")
    
    extra = {
        'correlation_id': correlation_id,
        'request_method': request.method,
        'request_path': str(request.url.path),
        'duration_ms': duration_ms,
        'status_code': status_code
    }
    
    logger.info(
        f"Request completed: {request.method} {request.url.path} - {status_code} ({duration_ms:.2f}ms)",
        extra=extra
    )


def log_database_query(query: str, duration_ms: float, correlation_id: Optional[str] = None) -> None:
    """Log database query with performance metrics."""
    logger = logging.getLogger("location_intelligence.database")
    
    extra = {
        'correlation_id': correlation_id or get_correlation_id(),
        'duration_ms': duration_ms,
        'query_type': query.split()[0].upper() if query else 'UNKNOWN'
    }
    
    logger.debug(f"Database query executed ({duration_ms:.2f}ms): {query[:100]}...", extra=extra)


def log_cache_operation(operation: str, key: str, hit: bool, correlation_id: Optional[str] = None) -> None:
    """Log cache operations."""
    logger = logging.getLogger("location_intelligence.cache")
    
    extra = {
        'correlation_id': correlation_id or get_correlation_id(),
        'cache_operation': operation,
        'cache_key': key,
        'cache_hit': hit
    }
    
    logger.debug(f"Cache {operation}: {key} ({'HIT' if hit else 'MISS'})", extra=extra)


def log_error(error: Exception, context: Optional[Dict[str, Any]] = None, correlation_id: Optional[str] = None) -> None:
    """Log errors with context information."""
    logger = logging.getLogger("location_intelligence.errors")
    
    extra = {
        'correlation_id': correlation_id or get_correlation_id(),
        'error_type': type(error).__name__,
        'error_message': str(error),
        'context': context or {}
    }
    
    logger.error(f"Error occurred: {type(error).__name__}: {str(error)}", extra=extra, exc_info=True)