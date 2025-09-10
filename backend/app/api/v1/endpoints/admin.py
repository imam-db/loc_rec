"""
Admin endpoints for system management and maintenance.

These endpoints provide administrative functionality for:
- Manual job execution
- Cache management
- System monitoring
- Data maintenance
"""

import logging
from typing import Dict, Any
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api import deps
from app.services.analytics import AnalyticsService
from app.services.background_jobs import (
    manual_score_recalculation,
    manual_cache_warming
)
from app.services.cache import cache_service
from app.services.heatmap import HeatmapService
from app.models.user import User, SubscriptionTier
from app.core.config import settings
from app.core.monitoring import get_system_performance_summary
from app.core.error_tracking import get_error_summary, get_active_alerts

logger = logging.getLogger(__name__)

router = APIRouter()


def get_admin_user(current_user: User = Depends(deps.get_current_user)) -> User:
    """Dependency to ensure only admin users can access admin endpoints."""
    if current_user.subscription_tier not in [SubscriptionTier.BUSINESS, SubscriptionTier.ENTERPRISE]:
        raise HTTPException(
            status_code=403,
            detail="Admin access required. Only Business and Enterprise users can access admin endpoints."
        )
    return current_user


@router.post("/recalculate-scores")
async def trigger_score_recalculation(
    city: str = Query("surabaya", description="City to recalculate scores for"),
    force_refresh: bool = Query(True, description="Whether to recalculate existing scores"),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Manually trigger score recalculation for a specific city.
    
    This endpoint allows administrators to force recalculation of all
    location scores for a city, useful after data updates or algorithm changes.
    """
    logger.info(f"Admin {admin_user.email} triggered score recalculation for {city}")
    
    try:
        stats = manual_score_recalculation(city=city, force_refresh=force_refresh)
        
        if "error" in stats:
            raise HTTPException(
                status_code=500,
                detail=f"Score recalculation failed: {stats['error']}"
            )
        
        return {
            "status": "success",
            "message": f"Score recalculation completed for {city}",
            "statistics": stats,
            "city": city,
            "force_refresh": force_refresh
        }
        
    except Exception as e:
        logger.error(f"Admin score recalculation failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Score recalculation failed: {str(e)}"
        )


@router.post("/warm-cache")
async def trigger_cache_warming(
    city: str = Query("surabaya", description="City to warm cache for"),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Manually trigger cache warming for a specific city.
    
    This endpoint preloads frequently accessed heatmap data into Redis cache
    to improve API response times.
    """
    logger.info(f"Admin {admin_user.email} triggered cache warming for {city}")
    
    try:
        stats = manual_cache_warming(city=city)
        
        if "error" in stats:
            raise HTTPException(
                status_code=500,
                detail=f"Cache warming failed: {stats['error']}"
            )
        
        return {
            "status": "success",
            "message": f"Cache warming completed for {city}",
            "statistics": stats,
            "city": city
        }
        
    except Exception as e:
        logger.error(f"Admin cache warming failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Cache warming failed: {str(e)}"
        )


@router.delete("/cache")
async def clear_cache(
    city: str = Query(None, description="Specific city to clear cache for"),
    category: str = Query(None, description="Specific category to clear cache for"),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Clear Redis cache for heatmap data.
    
    Can clear cache for:
    - All data (no parameters)
    - Specific city (city parameter only)
    - Specific city and category (both parameters)
    """
    logger.info(f"Admin {admin_user.email} clearing cache - city: {city}, category: {category}")
    
    try:
        if city:
            # Clear cache for specific city/category
            success = cache_service.invalidate_heatmap_cache(city, category)
            
            if success:
                scope = f"city: {city}"
                if category:
                    scope += f", category: {category}"
                
                return {
                    "status": "success",
                    "message": f"Cache cleared for {scope}",
                    "city": city,
                    "category": category
                }
            else:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to clear cache"
                )
        else:
            # Clear all heatmap cache
            cities = ["surabaya"]  # Add more cities as needed
            total_cleared = 0
            
            for city_name in cities:
                if cache_service.invalidate_heatmap_cache(city_name):
                    total_cleared += 1
            
            return {
                "status": "success",
                "message": f"Cache cleared for {total_cleared} cities",
                "cities_cleared": total_cleared
            }
        
    except Exception as e:
        logger.error(f"Admin cache clearing failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Cache clearing failed: {str(e)}"
        )


@router.get("/cache-info")
async def get_cache_info(
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get detailed information about Redis cache status and usage.
    """
    try:
        cache_info = cache_service.get_cache_info()
        
        return {
            "status": "success",
            "cache_info": cache_info
        }
        
    except Exception as e:
        logger.error(f"Failed to get cache info: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get cache info: {str(e)}"
        )


@router.get("/system-stats")
async def get_system_statistics(
    db: Session = Depends(deps.get_db),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get comprehensive system statistics for monitoring and analysis.
    """
    try:
        from app.models.geo import GeoHexFeature, HexScore
        from app.models.user import User as UserModel
        from sqlalchemy import func, distinct
        
        # Database statistics
        hex_features_count = db.query(GeoHexFeature).count()
        hex_scores_count = db.query(HexScore).count()
        users_count = db.query(UserModel).count()
        
        # Score statistics by category
        category_stats = {}
        for category in settings.SUPPORTED_BUSINESS_CATEGORIES:
            stats = HeatmapService.get_heatmap_statistics(
                db=db,
                city="surabaya",
                category=category
            )
            category_stats[category] = stats
        
        # User statistics by subscription tier
        user_tier_stats = db.query(
            UserModel.subscription_tier,
            func.count(UserModel.id).label('count')
        ).group_by(UserModel.subscription_tier).all()
        
        user_tiers = {tier.name: count for tier, count in user_tier_stats}
        
        # Cache information
        cache_info = cache_service.get_cache_info()
        
        return {
            "status": "success",
            "database_stats": {
                "hex_features": hex_features_count,
                "hex_scores": hex_scores_count,
                "users": users_count
            },
            "category_stats": category_stats,
            "user_tier_distribution": user_tiers,
            "cache_info": cache_info,
            "supported_categories": settings.SUPPORTED_BUSINESS_CATEGORIES,
            "system_config": {
                "max_locations_per_comparison": settings.MAX_LOCATIONS_PER_COMPARISON,
                "max_branches_for_optimization": settings.MAX_BRANCHES_FOR_OPTIMIZATION,
                "min_branch_distance_km": settings.MIN_BRANCH_DISTANCE_KM
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get system statistics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get system statistics: {str(e)}"
        )


@router.post("/precompute-city")
async def precompute_city_scores(
    city: str = Query(..., description="City to precompute scores for"),
    force_refresh: bool = Query(False, description="Whether to recalculate existing scores"),
    db: Session = Depends(deps.get_db),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Precompute scores for all hexagons in a specific city.
    
    This is useful when adding a new city or after significant data updates.
    """
    logger.info(f"Admin {admin_user.email} triggered precomputation for {city}")
    
    try:
        stats = HeatmapService.precompute_all_scores(
            db=db,
            city=city,
            force_refresh=force_refresh
        )
        
        # Invalidate cache for the city
        for category in settings.SUPPORTED_BUSINESS_CATEGORIES:
            cache_service.invalidate_heatmap_cache(city, category)
        
        return {
            "status": "success",
            "message": f"Precomputation completed for {city}",
            "statistics": stats,
            "city": city,
            "force_refresh": force_refresh
        }
        
    except Exception as e:
        logger.error(f"Admin precomputation failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Precomputation failed: {str(e)}"
        )


@router.get("/analytics")
async def get_usage_analytics(
    days: int = Query(30, description="Number of days to analyze", ge=1, le=365),
    user_id: str = Query(None, description="Specific user ID to analyze"),
    db: Session = Depends(deps.get_db),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get comprehensive usage analytics for the specified period.
    
    Provides insights into API usage patterns, user behavior, and system performance.
    """
    try:
        from app.services.analytics import analytics_service
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        analytics = await analytics_service.get_usage_analytics(
            db=db,
            start_date=start_date,
            user_id=user_id
        )
        
        logger.info(f"Admin {admin_user.email} accessed analytics for {days} days")
        
        return {
            "status": "success",
            "analytics": analytics
        }
        
    except Exception as e:
        logger.error(f"Failed to get usage analytics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get usage analytics: {str(e)}"
        )


@router.get("/performance-metrics")
async def get_performance_metrics(
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get real-time performance metrics from the monitoring system.
    """
    try:
        from app.core.monitoring import performance_monitor
        
        overall_stats = performance_monitor.get_overall_stats()
        
        # Get endpoint performance statistics
        endpoint_stats = {}
        for endpoint_key, response_times in performance_monitor.endpoint_stats.items():
            if response_times:
                method, endpoint = endpoint_key.split(":", 1)
                stats = performance_monitor.get_endpoint_stats(endpoint, method)
                endpoint_stats[endpoint_key] = stats
        
        # Get database performance statistics
        db_stats = {}
        for query_key, query_times in performance_monitor.db_stats.items():
            if query_times:
                query_type, table = query_key.split(":", 1)
                stats = performance_monitor.get_db_stats(query_type, table)
                db_stats[query_key] = stats
        
        logger.info(f"Admin {admin_user.email} accessed performance metrics")
        
        return {
            "status": "success",
            "performance_metrics": {
                "overall": overall_stats,
                "endpoints": endpoint_stats,
                "database": db_stats,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get performance metrics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get performance metrics: {str(e)}"
        )


@router.get("/error-summary")
async def get_error_summary(
    hours: int = Query(24, description="Number of hours to analyze", ge=1, le=168),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get error summary and tracking information for the specified period.
    """
    try:
        from app.core.error_tracking import error_tracker
        
        error_summary = error_tracker.get_error_summary(hours=hours)
        
        logger.info(f"Admin {admin_user.email} accessed error summary for {hours} hours")
        
        return {
            "status": "success",
            "error_summary": error_summary
        }
        
    except Exception as e:
        logger.error(f"Failed to get error summary: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get error summary: {str(e)}"
        )


@router.get("/error-details/{error_id}")
async def get_error_details(
    error_id: str,
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get detailed information about a specific error.
    """
    try:
        from app.core.error_tracking import error_tracker
        
        error_details = error_tracker.get_error_details(error_id)
        
        if not error_details:
            raise HTTPException(
                status_code=404,
                detail=f"Error with ID {error_id} not found"
            )
        
        logger.info(f"Admin {admin_user.email} accessed error details for {error_id}")
        
        return {
            "status": "success",
            "error_details": error_details
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get error details: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get error details: {str(e)}"
        )


@router.get("/user-usage/{user_id}")
async def get_user_usage_summary(
    user_id: str,
    days: int = Query(30, description="Number of days to analyze", ge=1, le=365),
    db: Session = Depends(deps.get_db),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get detailed usage summary for a specific user.
    """
    try:
        from app.services.analytics import analytics_service
        
        usage_summary = await analytics_service.get_user_usage_summary(
            db=db,
            user_id=user_id,
            days=days
        )
        
        if "error" in usage_summary:
            raise HTTPException(
                status_code=404,
                detail=usage_summary["error"]
            )
        
        logger.info(f"Admin {admin_user.email} accessed usage summary for user {user_id}")
        
        return {
            "status": "success",
            "user_usage": usage_summary
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get user usage summary: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get user usage summary: {str(e)}"
        )

@router.get("/business-insights")
async def get_business_insights(
    db: Session = Depends(deps.get_db),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get comprehensive business insights from usage data.
    """
    try:
        analytics_service = AnalyticsService(db)
        insights = await analytics_service.get_business_insights()
        
        logger.info(f"Admin {admin_user.email} accessed business insights")
        
        return {
            "status": "success",
            "business_insights": insights
        }
        
    except Exception as e:
        logger.error(f"Failed to get business insights: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get business insights: {str(e)}"
        )


@router.get("/geographic-insights")
async def get_geographic_insights(
    db: Session = Depends(deps.get_db),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get geographic usage patterns and insights.
    """
    try:
        analytics_service = AnalyticsService(db)
        insights = await analytics_service.get_geographic_insights()
        
        logger.info(f"Admin {admin_user.email} accessed geographic insights")
        
        return {
            "status": "success",
            "geographic_insights": insights
        }
        
    except Exception as e:
        logger.error(f"Failed to get geographic insights: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get geographic insights: {str(e)}"
        )


@router.get("/monitoring-dashboard")
async def get_monitoring_dashboard(
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get comprehensive monitoring dashboard data.
    """
    try:
        # Get performance summary
        performance_data = await get_system_performance_summary()
        
        # Get error tracking health
        from app.core.error_tracking import get_error_tracking_health
        error_health = get_error_tracking_health()
        
        # Get system metrics
        from app.core.monitoring import performance_monitor
        system_metrics = performance_monitor.get_system_metrics()
        
        logger.info(f"Admin {admin_user.email} accessed monitoring dashboard")
        
        return {
            "status": "success",
            "dashboard": {
                "performance": performance_data,
                "error_tracking": error_health,
                "system_metrics": system_metrics,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get monitoring dashboard: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get monitoring dashboard: {str(e)}"
        )


@router.get("/system-performance")
async def get_system_performance(
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get comprehensive system performance metrics.
    """
    try:
        performance_summary = await get_system_performance_summary()
        
        logger.info(f"Admin {admin_user.email} accessed system performance metrics")
        
        return {
            "status": "success",
            "performance": performance_summary
        }
        
    except Exception as e:
        logger.error(f"Failed to get system performance: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get system performance: {str(e)}"
        )


@router.get("/error-tracking")
async def get_error_tracking_data(
    hours: int = Query(24, description="Hours to analyze", ge=1, le=168),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get comprehensive error tracking data.
    """
    try:
        error_summary = await get_error_summary(hours)
        active_alerts = await get_active_alerts()
        
        logger.info(f"Admin {admin_user.email} accessed error tracking data")
        
        return {
            "status": "success",
            "error_tracking": {
                "summary": error_summary,
                "active_alerts": active_alerts,
                "period_hours": hours
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get error tracking data: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get error tracking data: {str(e)}"
        )


@router.get("/real-time-analytics")
async def get_real_time_analytics(
    db: Session = Depends(deps.get_db),
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Get real-time analytics from Redis cache.
    """
    try:
        analytics_service = AnalyticsService(db)
        real_time_metrics = await analytics_service.get_real_time_metrics()
        
        logger.info(f"Admin {admin_user.email} accessed real-time analytics")
        
        return {
            "status": "success",
            "real_time_analytics": real_time_metrics
        }
        
    except Exception as e:
        logger.error(f"Failed to get real-time analytics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get real-time analytics: {str(e)}"
        )


@router.post("/acknowledge-alert/{alert_id}")
async def acknowledge_alert(
    alert_id: str,
    admin_user: User = Depends(get_admin_user)
) -> Dict[str, Any]:
    """
    Acknowledge an active alert.
    """
    try:
        from app.core.error_tracking import error_tracker
        
        success = await error_tracker.acknowledge_alert(alert_id, admin_user.email)
        
        if not success:
            raise HTTPException(
                status_code=404,
                detail=f"Alert {alert_id} not found"
            )
        
        logger.info(f"Admin {admin_user.email} acknowledged alert {alert_id}")
        
        return {
            "status": "success",
            "message": f"Alert {alert_id} acknowledged",
            "acknowledged_by": admin_user.email
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to acknowledge alert: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to acknowledge alert: {str(e)}"
        )