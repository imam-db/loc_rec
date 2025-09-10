import logging
import time
from typing import Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session
import h3

from app.api import deps
from app.schemas.location import (
    LocationScore, ScoreFactor, HeatmapResponse, 
    HexScoreData, TopArea, HeatmapMetadata,
    ComparisonResponse, MultiBranchRequest, MultiBranchResponse,
    BusinessRecommendationRequest, BusinessRecommendationResponse
)
from app.services.scoring import ScoringEngine
from app.services.auth import AuthService
from app.services.heatmap import HeatmapService
from app.services.cache import cache_service
from app.services.analytics import analytics_service, AnalyticsService
from app.core.monitoring import monitor_api_call
from app.core.logging import get_correlation_id
from app.models.geo import GeoHexFeature, HexScore
from app.models.user import User
from app.core.config import settings
from app.core.exceptions import (
    InvalidLocationError, 
    DataUnavailableError, 
    ScoringEngineError,
    ValidationError
)
from app.core.logging import get_logger, get_correlation_id
from app.core.monitoring import monitor_api_performance
from app.core.error_tracking import error_tracker, ErrorSeverity, ErrorCategory

# Configure logging
logger = get_logger("location_intelligence.locations")

router = APIRouter()


@router.get("/score", response_model=LocationScore)
@monitor_api_performance("/locations/score", "GET")
async def get_location_score(
    request: Request,
    coordinates: tuple[float, float] = Depends(deps.validate_coordinates),
    category: str = Depends(deps.validate_business_category),
    db: Session = Depends(deps.get_db),
    current_user: Optional[deps.User] = Depends(deps.get_current_user_optional)
) -> LocationScore:
    """
    Get location score for a specific business category at given coordinates
    
    This endpoint analyzes a location's business potential based on:
    - Population density and demographics
    - Competition analysis
    - Accessibility and infrastructure
    - Risk factors
    
    Returns a score from 0-100 with detailed factors and recommendations.
    """
    lat, lon = coordinates
    
    # Check quota for authenticated users
    if current_user:
        # Reset quota if needed
        current_user.reset_quota_if_needed()
        
        # Check if user has quota remaining
        if not current_user.has_quota:
            raise HTTPException(
                status_code=429,
                detail={
                    "error": "API quota exceeded",
                    "current_usage": current_user.api_quota_used,
                    "quota_limit": current_user.quota_limit,
                    "reset_date": current_user.api_quota_reset.isoformat(),
                    "subscription_tier": current_user.subscription_tier.value
                }
            )
        
        # Increment quota usage
        current_user.increment_quota_usage()
        db.commit()
    
    try:
        # Convert coordinates to H3 hex ID (resolution 8)
        h3_id = h3.geo_to_h3(lat, lon, 8)
        logger.info(f"Analyzing location: lat={lat}, lon={lon}, h3_id={h3_id}, category={category}")
        
        # Track analytics with enhanced monitoring
        start_time = time.time()
        correlation_id = get_correlation_id()
        
        # Initialize analytics service
        analytics = AnalyticsService(db)
        
        # Track API usage with new analytics service
        await analytics.track_api_usage(
            user_id=current_user.id if current_user else None,
            endpoint="/locations/score",
            method="GET",
            lat=lat,
            lon=lon,
            category=category,
            success=True,
            correlation_id=correlation_id
        )
        
        # Also keep the old logging for backward compatibility
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/score",
            lat=str(lat)[:10],  # Truncate for privacy
            lon=str(lon)[:10],
            category=category,
            success=True
        )
        
        # Check if we have precomputed scores for this hex and category
        cached_score = db.query(HexScore).filter(
            HexScore.h3_id == h3_id,
            HexScore.category == category
        ).first()
        
        if cached_score:
            logger.info(f"Using cached score for {h3_id}, category {category}")
            return LocationScore(
                score=int(cached_score.score),
                h3_id=h3_id,
                factors=[
                    ScoreFactor(**factor) for factor in cached_score.factors.get("factors", [])
                ],
                recommendation=cached_score.factors.get("recommendation", "Analisis lokasi tersedia"),
                confidence=cached_score.confidence
            )
        
        # Get hex features from database
        hex_features = db.query(GeoHexFeature).filter(
            GeoHexFeature.h3_id == h3_id
        ).first()
        
        if not hex_features:
            # For MVP, we'll return a default response for areas without data
            logger.warning(f"No data available for hex {h3_id}")
            raise DataUnavailableError(
                f"Area at coordinates ({lat}, {lon})", 
                h3_id
            )
        
        # Calculate score using scoring engine
        scoring_engine = ScoringEngine()
        
        try:
            score = scoring_engine.calculate_score(hex_features, category)
            factors = scoring_engine.calculate_factors(hex_features, category)
            recommendation = scoring_engine.generate_recommendation(
                score, factors, category
            )
            confidence = scoring_engine.calculate_confidence(hex_features, category)
            
            # Cache the computed score for future requests
            new_score = HexScore(
                h3_id=h3_id,
                category=category,
                score=score,
                factors={
                    "factors": [factor.dict() for factor in factors],
                    "recommendation": recommendation
                },
                confidence=confidence
            )
            db.add(new_score)
            db.commit()
            
            logger.info(f"Computed and cached new score: {score} for {h3_id}, category {category}")
            
            # Track successful analytics
            response_time_ms = (time.time() - start_time) * 1000
            await analytics_service.track_api_usage(
                endpoint="/locations/score",
                method="GET",
                response_time_ms=response_time_ms,
                status_code=200,
                user_id=current_user.id if current_user else None,
                subscription_tier=current_user.subscription_tier.value if current_user else None,
                lat=lat,
                lon=lon,
                category=category
            )
            
            return LocationScore(
                score=int(score),
                h3_id=h3_id,
                factors=factors,
                recommendation=recommendation,
                confidence=confidence
            )
            
        except Exception as e:
            logger.error(f"Scoring engine error for {h3_id}, category {category}: {str(e)}")
            
            # Track error
            error_tracker.track_error(
                exception=e,
                severity=ErrorSeverity.HIGH,
                category=ErrorCategory.BUSINESS_LOGIC,
                user_id=current_user.id if current_user else None,
                endpoint="/locations/score",
                method="GET",
                context={"h3_id": h3_id, "category": category, "lat": lat, "lon": lon}
            )
            
            raise ScoringEngineError(h3_id, category, str(e))
            
    except InvalidLocationError as e:
        # Track error
        error_tracker.track_error(
            exception=e,
            severity=ErrorSeverity.LOW,
            category=ErrorCategory.VALIDATION,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/score",
            method="GET",
            context={"lat": lat, "lon": lon, "category": category}
        )
        
        # Log failed API usage
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/score",
            lat=str(lat)[:10],
            lon=str(lon)[:10],
            category=category,
            success=False,
            error_code="INVALID_LOCATION"
        )
        raise
    except DataUnavailableError as e:
        # Track error
        error_tracker.track_error(
            exception=e,
            severity=ErrorSeverity.MEDIUM,
            category=ErrorCategory.SYSTEM,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/score",
            method="GET",
            context={"lat": lat, "lon": lon, "category": category}
        )
        
        # Log failed API usage
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/score",
            lat=str(lat)[:10],
            lon=str(lon)[:10],
            category=category,
            success=False,
            error_code="DATA_UNAVAILABLE"
        )
        raise
    except ScoringEngineError as e:
        # Log failed API usage
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/score",
            lat=str(lat)[:10],
            lon=str(lon)[:10],
            category=category,
            success=False,
            error_code="SCORING_ENGINE_ERROR"
        )
        raise
    except Exception as e:
        logger.error(f"Unexpected error in location scoring: {str(e)}")
        # Log failed API usage
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/score",
            lat=str(lat)[:10],
            lon=str(lon)[:10],
            category=category,
            success=False,
            error_code="INTERNAL_ERROR"
        )
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while analyzing the location"
        )


@router.get("/heatmap", response_model=HeatmapResponse)
async def get_heatmap_data(
    city: str = Query(..., description="City name (e.g., 'surabaya')"),
    category: str = Depends(deps.validate_business_category),
    min_score: Optional[float] = Query(None, ge=0, le=100, description="Minimum score threshold"),
    limit: Optional[int] = Query(None, ge=1, le=5000, description="Maximum hexagons to return"),
    db: Session = Depends(deps.get_db),
    current_user: Optional[deps.User] = Depends(deps.get_current_user_optional)
) -> HeatmapResponse:
    """
    Get heatmap data for business opportunities across a city.
    
    This endpoint provides:
    - Hexagon-based score data for map visualization
    - Top 5 scoring areas with descriptions
    - Statistical metadata about the dataset
    
    Data is cached for 30 minutes to improve performance.
    """
    try:
        # Check quota for authenticated users
        if current_user:
            current_user.reset_quota_if_needed()
            
            if not current_user.has_quota:
                raise HTTPException(
                    status_code=429,
                    detail={
                        "error": "API quota exceeded",
                        "current_usage": current_user.api_quota_used,
                        "quota_limit": current_user.quota_limit,
                        "reset_date": current_user.api_quota_reset.isoformat(),
                        "subscription_tier": current_user.subscription_tier.value
                    }
                )
            
            current_user.increment_quota_usage()
            db.commit()
        
        logger.info(f"Heatmap request: city={city}, category={category}, min_score={min_score}, limit={limit}")
        
        # Try to get data from cache first
        cache_key_data = f"{city}:{category}"
        cached_heatmap = cache_service.get_heatmap_data(city, category)
        cached_top_areas = cache_service.get_top_areas(city, category)
        cached_stats = cache_service.get_heatmap_stats(city, category)
        
        if cached_heatmap and cached_top_areas and cached_stats:
            logger.info(f"Serving heatmap from cache: {cache_key_data}")
            
            # Apply filters to cached data if needed
            hex_scores = cached_heatmap
            if min_score is not None:
                hex_scores = [h for h in hex_scores if h["score"] >= min_score]
            if limit is not None:
                hex_scores = hex_scores[:limit]
            
            # Convert to response models
            hex_score_models = [HexScoreData(**hex_data) for hex_data in hex_scores]
            top_area_models = [TopArea(**area_data) for area_data in cached_top_areas]
            
            # Add cache metadata
            cached_stats["generated_at"] = datetime.utcnow().isoformat()
            cached_stats["cache_ttl_minutes"] = 30
            metadata = HeatmapMetadata(**cached_stats)
            
            return HeatmapResponse(
                city=city,
                category=category,
                hex_scores=hex_score_models,
                top_areas=top_area_models,
                metadata=metadata
            )
        
        # Generate fresh data if not in cache
        logger.info(f"Generating fresh heatmap data: {cache_key_data}")
        
        # Get heatmap data from database
        hex_data = HeatmapService.get_heatmap_data(
            db=db,
            city=city,
            category=category,
            min_score=min_score,
            limit=limit
        )
        
        if not hex_data:
            raise DataUnavailableError(f"No heatmap data available for {city}, category {category}")
        
        # Get top areas
        top_areas_data = HeatmapService.get_top_areas(
            db=db,
            city=city,
            category=category,
            limit=5
        )
        
        # Get statistics
        stats_data = HeatmapService.get_heatmap_statistics(
            db=db,
            city=city,
            category=category
        )
        
        # Cache the data for future requests
        cache_service.set_heatmap_data(city, category, hex_data, ttl_minutes=30)
        cache_service.set_top_areas(city, category, top_areas_data, ttl_minutes=30)
        cache_service.set_heatmap_stats(city, category, stats_data, ttl_minutes=60)
        
        # Convert to response models
        hex_score_models = [HexScoreData(**hex_item) for hex_item in hex_data]
        top_area_models = [TopArea(**area_item) for area_item in top_areas_data]
        
        # Add metadata
        stats_data["generated_at"] = datetime.utcnow().isoformat()
        stats_data["cache_ttl_minutes"] = 30
        metadata = HeatmapMetadata(**stats_data)
        
        # Log successful API usage
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/heatmap",
            category=category,
            success=True
        )
        
        return HeatmapResponse(
            city=city,
            category=category,
            hex_scores=hex_score_models,
            top_areas=top_area_models,
            metadata=metadata
        )
        
    except DataUnavailableError as e:
        # Log failed API usage
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/heatmap",
            category=category,
            success=False,
            error_code="DATA_UNAVAILABLE"
        )
        raise HTTPException(
            status_code=404,
            detail={
                "error": "Data unavailable",
                "message": str(e),
                "city": city,
                "category": category
            }
        )
    except Exception as e:
        logger.error(f"Unexpected error in heatmap endpoint: {str(e)}")
        # Log failed API usage
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/heatmap",
            category=category,
            success=False,
            error_code="INTERNAL_ERROR"
        )
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while generating heatmap data"
        )


@router.get("/compare", response_model=ComparisonResponse)
async def compare_locations(
    locations: str = Query(..., description="JSON array of locations to compare (max 3)"),
    category: str = Depends(deps.validate_business_category),
    db: Session = Depends(deps.get_db),
    current_user: Optional[deps.User] = Depends(deps.get_current_user_optional)
) -> ComparisonResponse:
    """
    Compare multiple locations for a specific business category.
    
    This endpoint analyzes 2-3 locations side-by-side, providing:
    - Individual scores and factors for each location
    - Pros and cons for each location
    - Recommendation for the best location
    - Overall comparison summary
    
    Locations should be provided as JSON array string:
    [{"lat": -7.282, "lon": 112.797, "name": "Location A"}, ...]
    """
    try:
        import json
        from app.services.optimization import OptimizationService
        from app.schemas.location import LocationInput
        
        # Check quota for authenticated users
        if current_user:
            current_user.reset_quota_if_needed()
            
            if not current_user.has_quota:
                raise HTTPException(
                    status_code=429,
                    detail={
                        "error": "API quota exceeded",
                        "current_usage": current_user.api_quota_used,
                        "quota_limit": current_user.quota_limit,
                        "reset_date": current_user.api_quota_reset.isoformat(),
                        "subscription_tier": current_user.subscription_tier.value
                    }
                )
            
            current_user.increment_quota_usage()
            db.commit()
        
        # Parse locations JSON
        try:
            locations_data = json.loads(locations)
            location_inputs = [LocationInput(**loc) for loc in locations_data]
        except (json.JSONDecodeError, ValueError) as e:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid locations format: {str(e)}"
            )
        
        logger.info(f"Comparing {len(location_inputs)} locations for category {category}")
        
        # Perform comparison
        result = OptimizationService.compare_locations(
            locations=location_inputs,
            category=category,
            db=db
        )
        
        # Log successful API usage
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/compare",
            category=category,
            success=True
        )
        
        return result
        
    except (InvalidLocationError, ValidationError) as e:
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/compare",
            category=category,
            success=False,
            error_code="VALIDATION_ERROR"
        )
        raise HTTPException(status_code=400, detail=str(e))
    except DataUnavailableError as e:
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/compare",
            category=category,
            success=False,
            error_code="DATA_UNAVAILABLE"
        )
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error in location comparison: {str(e)}")
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/compare",
            category=category,
            success=False,
            error_code="INTERNAL_ERROR"
        )
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while comparing locations"
        )


@router.post("/multi-branch", response_model=MultiBranchResponse)
async def optimize_multi_branch(
    request: MultiBranchRequest,
    db: Session = Depends(deps.get_db),
    current_user: Optional[deps.User] = Depends(deps.get_current_user_optional)
) -> MultiBranchResponse:
    """
    Optimize placement of multiple branches with distance constraints.
    
    This endpoint provides multi-branch optimization for franchise planning:
    - Finds optimal locations for multiple branches
    - Ensures minimum distance between branches (default 1.5km)
    - Considers score thresholds and city boundaries
    - Returns ranked branch locations with reasoning
    
    Useful for franchise owners planning multiple outlets without cannibalization.
    """
    try:
        from app.services.optimization import OptimizationService
        
        # Check quota for authenticated users (multi-branch uses more quota)
        if current_user:
            current_user.reset_quota_if_needed()
            
            # Multi-branch analysis uses 2x quota due to complexity
            quota_needed = 2
            if current_user.api_quota_used + quota_needed > current_user.quota_limit:
                raise HTTPException(
                    status_code=429,
                    detail={
                        "error": "API quota exceeded",
                        "current_usage": current_user.api_quota_used,
                        "quota_limit": current_user.quota_limit,
                        "quota_needed": quota_needed,
                        "reset_date": current_user.api_quota_reset.isoformat(),
                        "subscription_tier": current_user.subscription_tier.value
                    }
                )
            
            # Increment quota usage
            for _ in range(quota_needed):
                current_user.increment_quota_usage()
            db.commit()
        
        logger.info(f"Multi-branch optimization: {request.branch_count} branches for {request.category} in {request.city}")
        
        # Perform optimization
        result = OptimizationService.optimize_multi_branch(
            request=request,
            db=db
        )
        
        # Log successful API usage
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/multi-branch",
            category=request.category,
            success=True
        )
        
        return result
        
    except DataUnavailableError as e:
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/multi-branch",
            category=request.category,
            success=False,
            error_code="DATA_UNAVAILABLE"
        )
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error in multi-branch optimization: {str(e)}")
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/multi-branch",
            category=request.category if hasattr(request, 'category') else "unknown",
            success=False,
            error_code="INTERNAL_ERROR"
        )
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while optimizing branch locations"
        )


@router.post("/suggest", response_model=BusinessRecommendationResponse)
async def suggest_business_categories(
    request: BusinessRecommendationRequest,
    db: Session = Depends(deps.get_db),
    current_user: Optional[deps.User] = Depends(deps.get_current_user_optional)
) -> BusinessRecommendationResponse:
    """
    Get business category recommendations based on budget and location.
    
    This endpoint provides personalized business recommendations:
    - Analyzes budget to determine suitable business categories
    - Considers location-specific factors if coordinates provided
    - Estimates startup costs, revenue potential, and ROI
    - Provides success factors and risk analysis
    - Offers general business advice for the budget range
    
    Useful for entrepreneurs unsure about what business to start.
    """
    try:
        from app.services.optimization import OptimizationService
        
        # Check quota for authenticated users
        if current_user:
            current_user.reset_quota_if_needed()
            
            if not current_user.has_quota:
                raise HTTPException(
                    status_code=429,
                    detail={
                        "error": "API quota exceeded",
                        "current_usage": current_user.api_quota_used,
                        "quota_limit": current_user.quota_limit,
                        "reset_date": current_user.api_quota_reset.isoformat(),
                        "subscription_tier": current_user.subscription_tier.value
                    }
                )
            
            current_user.increment_quota_usage()
            db.commit()
        
        logger.info(f"Business recommendation request: budget={request.budget:,} IDR in {request.city}")
        
        # Generate recommendations
        result = OptimizationService.recommend_business_categories(
            request=request,
            db=db
        )
        
        # Log successful API usage
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/suggest",
            success=True
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Unexpected error in business recommendations: {str(e)}")
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id if current_user else None,
            endpoint="/locations/suggest",
            success=False,
            error_code="INTERNAL_ERROR"
        )
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while generating business recommendations"
        )


@router.get("/health")
async def locations_health(db: Session = Depends(deps.get_db)):
    """
    Health check endpoint for locations service
    
    Checks database connectivity and basic service functionality
    """
    try:
        from sqlalchemy import text
        
        # Test database connection
        result = db.execute(text("SELECT 1")).scalar()
        
        # Test H3 functionality
        test_h3 = h3.geo_to_h3(-7.282, 112.797, 8)
        
        # Count available hex features
        hex_count = db.query(GeoHexFeature).count()
        
        # Test cache service
        cache_info = cache_service.get_cache_info()
        
        return {
            "status": "healthy",
            "service": "locations",
            "database_connection": "ok" if result == 1 else "failed",
            "h3_functionality": "ok" if test_h3 else "failed",
            "available_hexes": hex_count,
            "supported_categories": settings.SUPPORTED_BUSINESS_CATEGORIES,
            "cache_service": cache_info
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "service": "locations",
            "error": str(e)
        }