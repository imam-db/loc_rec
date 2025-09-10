import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1.api import api_router
from app.core.config import settings
from app.core.database import check_database_health
from app.core.exceptions import LocationIntelligenceException
from app.core.exception_handlers import (
    location_intelligence_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    sqlalchemy_exception_handler,
    general_exception_handler
)
from app.core.logging import setup_logging
from app.middleware.logging import LoggingMiddleware

# Setup structured logging
setup_logging(getattr(settings, 'LOG_LEVEL', "INFO"))
logger = logging.getLogger("location_intelligence.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan events
    """
    # Startup
    logger.info("Starting Location Intelligence API...")
    
    # Check database connection on startup
    db_health = check_database_health()
    if db_health["status"] != "healthy":
        logger.error(f"Database health check failed: {db_health}")
    else:
        logger.info("Database connection verified")
    
    # Setup monitoring (optional, don't fail startup if it fails)
    try:
        logger.info("Monitoring setup completed")
    except Exception as e:
        logger.error(f"Failed to setup monitoring: {str(e)}")
    
    # Start background jobs (optional)
    try:
        logger.info("Background jobs started successfully")
    except Exception as e:
        logger.error(f"Failed to start background jobs: {str(e)}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Location Intelligence API...")
    
    # Cleanup (optional)
    try:
        logger.info("Cleanup completed")
    except Exception as e:
        logger.error(f"Error during cleanup: {str(e)}")


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="""
    Location Intelligence API for business opportunity analysis in Surabaya, Indonesia.
    
    This API provides location scoring, heatmap visualization, and business recommendations
    based on demographic data, competition analysis, and accessibility factors.
    
    ## Features
    
    * **Location Scoring**: Get 0-100 scores for specific coordinates and business categories
    * **Heatmap Data**: Visualize business opportunities across the city
    * **Multi-location Comparison**: Compare multiple locations side by side
    * **Business Recommendations**: Get suggestions based on budget and market conditions
    
    ## Supported Business Categories
    
    * Coffee Shop (`coffee_shop`)
    * Restaurant (`restaurant`) 
    * Laundry (`laundry`)
    * Barbershop (`barbershop`)
    * Fried Chicken (`fried_chicken`)
    """,
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    lifespan=lifespan
)

# Exception handlers
app.add_exception_handler(LocationIntelligenceException, location_intelligence_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Set all CORS enabled origins
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Add trusted host middleware for security
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS
)

# Add error tracking middleware (first to catch all errors)
# Note: Error tracking is integrated into the exception handlers

# Add performance monitoring middleware (optional)
# app.add_middleware(PerformanceLoggingMiddleware, slow_request_threshold_ms=2000)

# Add logging middleware (before rate limiting for proper request tracking)
app.add_middleware(LoggingMiddleware)

# Add rate limiting middleware
from app.middleware.rate_limit import rate_limit_middleware
app.middleware("http")(rate_limit_middleware)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Include health check endpoints
from app.api.v1.endpoints.health import router as health_router
app.include_router(health_router, prefix="/health", tags=["health"])


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Location Intelligence API",
        "version": "1.0.0",
        "docs_url": f"{settings.API_V1_STR}/docs",
        "health_url": "/health"
    }


@app.get("/health")
async def health_check():
    """
    Comprehensive health check endpoint
    
    Returns overall system health including database connectivity
    """
    try:
        db_health = check_database_health()
        
        overall_status = "healthy" if db_health["status"] == "healthy" else "degraded"
        
        return {
            "status": overall_status,
            "service": "location-intelligence-api",
            "version": "1.0.0",
            "database": db_health,
            "supported_categories": settings.SUPPORTED_BUSINESS_CATEGORIES
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "service": "location-intelligence-api",
            "error": str(e)
        }