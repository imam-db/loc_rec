"""
Health check endpoints for system status monitoring.
"""
import asyncio
import time
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.core.config import settings
from app.core.monitoring import get_system_performance_summary
from app.services.cache import cache_service

router = APIRouter()


@router.get("/health", response_model=Dict[str, Any])
async def health_check():
    """Basic health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT
    }


@router.get("/health/detailed", response_model=Dict[str, Any])
async def detailed_health_check(db: AsyncSession = Depends(get_db)):
    """Detailed health check with dependency status."""
    health_status = {
        "status": "healthy",
        "timestamp": time.time(),
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "checks": {}
    }
    
    # Check database connectivity
    try:
        start_time = time.time()
        result = await db.execute(text("SELECT 1"))
        db_duration = (time.time() - start_time) * 1000
        
        health_status["checks"]["database"] = {
            "status": "healthy",
            "response_time_ms": db_duration,
            "details": "PostgreSQL connection successful"
        }
    except Exception as e:
        health_status["checks"]["database"] = {
            "status": "unhealthy",
            "error": str(e),
            "details": "PostgreSQL connection failed"
        }
        health_status["status"] = "degraded"
    
    # Check Redis connectivity
    try:
        redis_client = cache_service.redis_client
        start_time = time.time()
        await redis_client.ping()
        redis_duration = (time.time() - start_time) * 1000
        
        health_status["checks"]["redis"] = {
            "status": "healthy",
            "response_time_ms": redis_duration,
            "details": "Redis connection successful"
        }
    except Exception as e:
        health_status["checks"]["redis"] = {
            "status": "unhealthy",
            "error": str(e),
            "details": "Redis connection failed"
        }
        health_status["status"] = "degraded"
    
    # Check PostGIS extension
    try:
        start_time = time.time()
        result = await db.execute(text("SELECT PostGIS_Version()"))
        postgis_version = result.scalar()
        postgis_duration = (time.time() - start_time) * 1000
        
        health_status["checks"]["postgis"] = {
            "status": "healthy",
            "response_time_ms": postgis_duration,
            "version": postgis_version,
            "details": "PostGIS extension available"
        }
    except Exception as e:
        health_status["checks"]["postgis"] = {
            "status": "unhealthy",
            "error": str(e),
            "details": "PostGIS extension check failed"
        }
        health_status["status"] = "degraded"
    
    # Check data availability
    try:
        start_time = time.time()
        result = await db.execute(text("SELECT COUNT(*) FROM geo_hex_features LIMIT 1"))
        data_count = result.scalar()
        data_duration = (time.time() - start_time) * 1000
        
        health_status["checks"]["data"] = {
            "status": "healthy" if data_count > 0 else "degraded",
            "response_time_ms": data_duration,
            "hex_features_count": data_count,
            "details": f"Found {data_count} hex features in database"
        }
        
        if data_count == 0:
            health_status["status"] = "degraded"
            
    except Exception as e:
        health_status["checks"]["data"] = {
            "status": "unhealthy",
            "error": str(e),
            "details": "Data availability check failed"
        }
        health_status["status"] = "degraded"
    
    return health_status


@router.get("/health/performance", response_model=Dict[str, Any])
async def performance_health_check():
    """Performance metrics health check."""
    try:
        performance_data = await get_system_performance_summary()
        
        # Determine health based on performance metrics
        status = "healthy"
        warnings = []
        
        # Check API response times
        api_stats = performance_data.get("api_performance", {})
        for endpoint, stats in api_stats.items():
            avg_response_time = stats.get("avg_response_time_ms", 0)
            error_rate = stats.get("error_rate", 0)
            
            if avg_response_time > 2000:  # 2 seconds
                warnings.append(f"High response time for {endpoint}: {avg_response_time:.2f}ms")
                status = "degraded"
            
            if error_rate > 0.05:  # 5% error rate
                warnings.append(f"High error rate for {endpoint}: {error_rate:.2%}")
                status = "degraded"
        
        # Check database query times
        db_stats = performance_data.get("database_performance", {})
        for query_type, stats in db_stats.items():
            avg_duration = stats.get("avg_duration_ms", 0)
            success_rate = stats.get("success_rate", 1)
            
            if avg_duration > 500:  # 500ms
                warnings.append(f"Slow database queries for {query_type}: {avg_duration:.2f}ms")
                status = "degraded"
            
            if success_rate < 0.95:  # 95% success rate
                warnings.append(f"Low database success rate for {query_type}: {success_rate:.2%}")
                status = "degraded"
        
        return {
            "status": status,
            "timestamp": time.time(),
            "performance_data": performance_data,
            "warnings": warnings
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "timestamp": time.time(),
            "error": str(e),
            "details": "Performance metrics collection failed"
        }


@router.get("/health/readiness", response_model=Dict[str, Any])
async def readiness_check(db: AsyncSession = Depends(get_db)):
    """Kubernetes readiness probe endpoint."""
    try:
        # Quick database check
        await db.execute(text("SELECT 1"))
        
        # Quick Redis check
        redis_client = cache_service.redis_client
        await redis_client.ping()
        
        return {
            "status": "ready",
            "timestamp": time.time()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "not_ready",
                "timestamp": time.time(),
                "error": str(e)
            }
        )


@router.get("/health/liveness", response_model=Dict[str, Any])
async def liveness_check():
    """Kubernetes liveness probe endpoint."""
    return {
        "status": "alive",
        "timestamp": time.time(),
        "uptime_seconds": time.time() - getattr(liveness_check, 'start_time', time.time())
    }


# Initialize start time for uptime calculation
liveness_check.start_time = time.time()


@router.get("/health/dependencies", response_model=Dict[str, Any])
async def dependencies_check(db: AsyncSession = Depends(get_db)):
    """Check all external dependencies."""
    dependencies = {}
    overall_status = "healthy"
    
    # Database dependency
    try:
        start_time = time.time()
        await db.execute(text("SELECT version()"))
        db_duration = (time.time() - start_time) * 1000
        
        dependencies["postgresql"] = {
            "status": "healthy",
            "response_time_ms": db_duration,
            "type": "database"
        }
    except Exception as e:
        dependencies["postgresql"] = {
            "status": "unhealthy",
            "error": str(e),
            "type": "database"
        }
        overall_status = "unhealthy"
    
    # Redis dependency
    try:
        redis_client = cache_service.redis_client
        start_time = time.time()
        await redis_client.ping()
        redis_duration = (time.time() - start_time) * 1000
        
        dependencies["redis"] = {
            "status": "healthy",
            "response_time_ms": redis_duration,
            "type": "cache"
        }
    except Exception as e:
        dependencies["redis"] = {
            "status": "unhealthy",
            "error": str(e),
            "type": "cache"
        }
        overall_status = "unhealthy"
    
    # PostGIS dependency
    try:
        start_time = time.time()
        result = await db.execute(text("SELECT PostGIS_Version()"))
        postgis_version = result.scalar()
        postgis_duration = (time.time() - start_time) * 1000
        
        dependencies["postgis"] = {
            "status": "healthy",
            "response_time_ms": postgis_duration,
            "version": postgis_version,
            "type": "extension"
        }
    except Exception as e:
        dependencies["postgis"] = {
            "status": "unhealthy",
            "error": str(e),
            "type": "extension"
        }
        overall_status = "unhealthy"
    
    return {
        "status": overall_status,
        "timestamp": time.time(),
        "dependencies": dependencies
    }