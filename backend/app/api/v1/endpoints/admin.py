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

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api import deps
from app.services.background_jobs import (
    manual_score_recalculation,
    manual_cache_warming
)
from app.services.cache import cache_service
from app.services.heatmap import HeatmapService
from app.models.user import User, SubscriptionTier
from app.core.config import settings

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