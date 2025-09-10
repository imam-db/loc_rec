"""
Global exception handlers for the FastAPI application
"""
import logging
from datetime import datetime
from typing import Union

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from pydantic import ValidationError as PydanticValidationError

from app.core.exceptions import LocationIntelligenceException
from app.core.error_tracking import track_error
from app.core.logging import get_correlation_id

# Configure logging
logger = logging.getLogger(__name__)


async def location_intelligence_exception_handler(
    request: Request, 
    exc: LocationIntelligenceException
) -> JSONResponse:
    """Handle custom LocationIntelligenceException"""
    
    # Track error for monitoring
    correlation_id = get_correlation_id()
    await track_error(
        exc,
        context={
            "error_code": exc.error_code,
            "path": str(request.url),
            "method": request.method,
            "details": exc.details
        },
        endpoint=str(request.url.path),
        correlation_id=correlation_id
    )
    
    logger.error(
        f"LocationIntelligenceException: {exc.error_code} - {exc.message}",
        extra={
            "error_code": exc.error_code,
            "status_code": exc.status_code,
            "path": str(request.url),
            "method": request.method,
            "details": exc.details
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "details": exc.details,
                "timestamp": exc.timestamp,
                "path": str(request.url)
            }
        }
    )


async def http_exception_handler(
    request: Request, 
    exc: HTTPException
) -> JSONResponse:
    """Handle FastAPI HTTPException"""
    
    logger.warning(
        f"HTTPException: {exc.status_code} - {exc.detail}",
        extra={
            "status_code": exc.status_code,
            "path": str(request.url),
            "method": request.method
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": "HTTP_ERROR",
                "message": exc.detail,
                "timestamp": datetime.utcnow().isoformat(),
                "path": str(request.url)
            }
        }
    )


async def validation_exception_handler(
    request: Request, 
    exc: Union[RequestValidationError, PydanticValidationError]
) -> JSONResponse:
    """Handle Pydantic validation errors"""
    
    errors = []
    for error in exc.errors():
        field = " -> ".join(str(loc) for loc in error["loc"])
        errors.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"],
            "input": error.get("input")
        })
    
    logger.warning(
        f"Validation error: {len(errors)} validation errors",
        extra={
            "path": str(request.url),
            "method": request.method,
            "errors": errors
        }
    )
    
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Input validation failed",
                "details": {
                    "validation_errors": errors
                },
                "timestamp": datetime.utcnow().isoformat(),
                "path": str(request.url)
            }
        }
    )


async def sqlalchemy_exception_handler(
    request: Request, 
    exc: SQLAlchemyError
) -> JSONResponse:
    """Handle SQLAlchemy database errors"""
    
    # Track database errors for monitoring
    correlation_id = get_correlation_id()
    await track_error(
        exc,
        context={
            "path": str(request.url),
            "method": request.method,
            "exception_type": type(exc).__name__
        },
        endpoint=str(request.url.path),
        correlation_id=correlation_id
    )
    
    logger.error(
        f"Database error: {str(exc)}",
        extra={
            "path": str(request.url),
            "method": request.method,
            "exception_type": type(exc).__name__
        }
    )
    
    return JSONResponse(
        status_code=503,
        content={
            "error": {
                "code": "DATABASE_ERROR",
                "message": "Database operation failed. Please try again later.",
                "timestamp": datetime.utcnow().isoformat(),
                "path": str(request.url)
            }
        }
    )


async def general_exception_handler(
    request: Request, 
    exc: Exception
) -> JSONResponse:
    """Handle unexpected exceptions"""
    
    # Track critical errors for immediate attention
    correlation_id = get_correlation_id()
    await track_error(
        exc,
        context={
            "path": str(request.url),
            "method": request.method,
            "exception_type": type(exc).__name__
        },
        endpoint=str(request.url.path),
        correlation_id=correlation_id
    )
    
    logger.error(
        f"Unexpected error: {str(exc)}",
        extra={
            "path": str(request.url),
            "method": request.method,
            "exception_type": type(exc).__name__
        },
        exc_info=True
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred. Please try again later.",
                "timestamp": datetime.utcnow().isoformat(),
                "path": str(request.url)
            }
        }
    )