import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import h3

from app.api import deps
from app.schemas.location import LocationScore, ScoreFactor
from app.services.scoring import ScoringEngine
from app.services.auth import AuthService
from app.models.geo import GeoHexFeature, HexScore
from app.models.user import User
from app.core.config import settings
from app.core.exceptions import (
    InvalidLocationError, 
    DataUnavailableError, 
    ScoringEngineError
)

# Configure logging
logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/score", response_model=LocationScore)
async def get_location_score(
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
        
        # Log API usage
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
            
            return LocationScore(
                score=int(score),
                h3_id=h3_id,
                factors=factors,
                recommendation=recommendation,
                confidence=confidence
            )
            
        except Exception as e:
            logger.error(f"Scoring engine error for {h3_id}, category {category}: {str(e)}")
            raise ScoringEngineError(h3_id, category, str(e))
            
    except InvalidLocationError as e:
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
        
        return {
            "status": "healthy",
            "service": "locations",
            "database_connection": "ok" if result == 1 else "failed",
            "h3_functionality": "ok" if test_h3 else "failed",
            "available_hexes": hex_count,
            "supported_categories": settings.SUPPORTED_BUSINESS_CATEGORIES
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "service": "locations",
            "error": str(e)
        }