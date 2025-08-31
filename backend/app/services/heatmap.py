"""
Heatmap data processing and precomputation service.

This module handles the generation of heatmap data by precomputing scores
for all hexagons and business categories, managing caching, and providing
efficient data retrieval for visualization.
"""

import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import asyncio

from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc

from app.models.geo import GeoHexFeature, HexScore
from app.services.scoring import ScoringEngine, BusinessCategory
from app.core.database import SessionLocal

logger = logging.getLogger(__name__)


class HeatmapService:
    """Service for managing heatmap data precomputation and retrieval."""
    
    @classmethod
    def precompute_all_scores(
        cls, 
        db: Session, 
        city: str = "surabaya",
        force_refresh: bool = False
    ) -> Dict[str, int]:
        """
        Precompute scores for all hexagons and business categories.
        
        Args:
            db: Database session
            city: City to precompute scores for
            force_refresh: Whether to recalculate existing scores
            
        Returns:
            Dictionary with computation statistics
        """
        logger.info(f"Starting score precomputation for city: {city}")
        
        # Get all hex features for the city
        hex_features = db.query(GeoHexFeature).filter(
            GeoHexFeature.city == city
        ).all()
        
        if not hex_features:
            logger.warning(f"No hex features found for city: {city}")
            return {"processed": 0, "created": 0, "updated": 0, "errors": 0}
        
        stats = {"processed": 0, "created": 0, "updated": 0, "errors": 0}
        
        # Process each hex for each business category
        for hex_feature in hex_features:
            for category in BusinessCategory:
                try:
                    stats["processed"] += 1
                    
                    # Check if score already exists
                    existing_score = db.query(HexScore).filter(
                        and_(
                            HexScore.h3_id == hex_feature.h3_id,
                            HexScore.category == category.value
                        )
                    ).first()
                    
                    # Skip if exists and not forcing refresh
                    if existing_score and not force_refresh:
                        continue
                    
                    # Calculate new score
                    location_score = ScoringEngine.calculate_score(hex_feature, category)
                    
                    # Prepare factors data for JSON storage
                    factors_data = {
                        "factors": [
                            {
                                "name": factor.name,
                                "value": factor.value,
                                "score": factor.score,
                                "description": factor.description,
                                "impact": factor.impact
                            }
                            for factor in location_score.factors
                        ],
                        "recommendation": location_score.recommendation
                    }
                    
                    if existing_score:
                        # Update existing score
                        existing_score.score = location_score.score
                        existing_score.factors = factors_data
                        existing_score.confidence = location_score.confidence
                        existing_score.created_at = datetime.utcnow()
                        stats["updated"] += 1
                    else:
                        # Create new score
                        new_score = HexScore(
                            h3_id=hex_feature.h3_id,
                            category=category.value,
                            score=location_score.score,
                            factors=factors_data,
                            confidence=location_score.confidence
                        )
                        db.add(new_score)
                        stats["created"] += 1
                    
                    # Commit every 100 records to avoid memory issues
                    if stats["processed"] % 100 == 0:
                        db.commit()
                        logger.info(f"Processed {stats['processed']} hex-category combinations")
                        
                except Exception as e:
                    logger.error(f"Error processing hex {hex_feature.h3_id}, category {category.value}: {str(e)}")
                    stats["errors"] += 1
                    continue
        
        # Final commit
        db.commit()
        
        logger.info(f"Precomputation completed. Stats: {stats}")
        return stats
    
    @classmethod
    def get_heatmap_data(
        cls,
        db: Session,
        city: str,
        category: str,
        min_score: Optional[float] = None,
        limit: Optional[int] = None
    ) -> List[Dict]:
        """
        Retrieve heatmap data for a specific city and business category.
        
        Args:
            db: Database session
            city: City name
            category: Business category
            min_score: Minimum score threshold
            limit: Maximum number of hexagons to return
            
        Returns:
            List of hexagon data with scores and geometries
        """
        query = db.query(
            HexScore.h3_id,
            HexScore.score,
            HexScore.confidence,
            GeoHexFeature.geom.ST_AsGeoJSON().label('geometry'),
            GeoHexFeature.pop_density,
            GeoHexFeature.income_proxy
        ).join(
            GeoHexFeature, HexScore.h3_id == GeoHexFeature.h3_id
        ).filter(
            and_(
                GeoHexFeature.city == city,
                HexScore.category == category
            )
        )
        
        # Apply filters
        if min_score is not None:
            query = query.filter(HexScore.score >= min_score)
        
        # Order by score descending
        query = query.order_by(desc(HexScore.score))
        
        # Apply limit
        if limit:
            query = query.limit(limit)
        
        results = query.all()
        
        # Convert to list of dictionaries
        heatmap_data = []
        for result in results:
            heatmap_data.append({
                "h3_id": result.h3_id,
                "score": result.score,
                "confidence": result.confidence,
                "geometry": result.geometry,
                "pop_density": result.pop_density,
                "income_proxy": result.income_proxy
            })
        
        return heatmap_data
    
    @classmethod
    def get_top_areas(
        cls,
        db: Session,
        city: str,
        category: str,
        limit: int = 5
    ) -> List[Dict]:
        """
        Get top scoring areas for a specific city and business category.
        
        Args:
            db: Database session
            city: City name
            category: Business category
            limit: Number of top areas to return
            
        Returns:
            List of top areas with scores and descriptions
        """
        results = db.query(
            HexScore.h3_id,
            HexScore.score,
            HexScore.confidence,
            HexScore.factors,
            GeoHexFeature.pop_density,
            GeoHexFeature.income_proxy,
            GeoHexFeature.competitor_count
        ).join(
            GeoHexFeature, HexScore.h3_id == GeoHexFeature.h3_id
        ).filter(
            and_(
                GeoHexFeature.city == city,
                HexScore.category == category
            )
        ).order_by(desc(HexScore.score)).limit(limit).all()
        
        top_areas = []
        for i, result in enumerate(results, 1):
            # Generate area description based on characteristics
            description = cls._generate_area_description(
                result.pop_density,
                result.income_proxy,
                result.competitor_count,
                result.score
            )
            
            top_areas.append({
                "rank": i,
                "h3_id": result.h3_id,
                "score": result.score,
                "confidence": result.confidence,
                "description": description,
                "area_name": f"Area {result.h3_id[:8]}",  # Simplified area naming
                "pop_density": result.pop_density,
                "income_proxy": result.income_proxy,
                "competitor_count": result.competitor_count
            })
        
        return top_areas
    
    @classmethod
    def get_heatmap_statistics(
        cls,
        db: Session,
        city: str,
        category: str
    ) -> Dict:
        """
        Get statistical information about heatmap data.
        
        Args:
            db: Database session
            city: City name
            category: Business category
            
        Returns:
            Dictionary with statistics
        """
        stats = db.query(
            func.count(HexScore.id).label('total_hexes'),
            func.avg(HexScore.score).label('avg_score'),
            func.min(HexScore.score).label('min_score'),
            func.max(HexScore.score).label('max_score'),
            func.avg(HexScore.confidence).label('avg_confidence')
        ).join(
            GeoHexFeature, HexScore.h3_id == GeoHexFeature.h3_id
        ).filter(
            and_(
                GeoHexFeature.city == city,
                HexScore.category == category
            )
        ).first()
        
        # Count hexes by score ranges
        from sqlalchemy import case
        score_ranges = db.query(
            func.sum(case((HexScore.score >= 80, 1), else_=0)).label('high_score'),
            func.sum(case((and_(HexScore.score >= 50, HexScore.score < 80), 1), else_=0)).label('medium_score'),
            func.sum(case((HexScore.score < 50, 1), else_=0)).label('low_score')
        ).join(
            GeoHexFeature, HexScore.h3_id == GeoHexFeature.h3_id
        ).filter(
            and_(
                GeoHexFeature.city == city,
                HexScore.category == category
            )
        ).first()
        
        return {
            "total_hexes": stats.total_hexes or 0,
            "avg_score": round(stats.avg_score or 0, 2),
            "min_score": stats.min_score or 0,
            "max_score": stats.max_score or 0,
            "avg_confidence": round(stats.avg_confidence or 0, 3),
            "score_distribution": {
                "high_score_count": score_ranges.high_score or 0,
                "medium_score_count": score_ranges.medium_score or 0,
                "low_score_count": score_ranges.low_score or 0
            }
        }
    
    @staticmethod
    def _generate_area_description(
        pop_density: int,
        income_proxy: int,
        competitor_count: int,
        score: float
    ) -> str:
        """Generate descriptive text for an area based on its characteristics."""
        
        # Determine primary characteristics
        characteristics = []
        
        if pop_density >= 12000:
            characteristics.append("kepadatan tinggi")
        elif pop_density >= 6000:
            characteristics.append("kepadatan sedang")
        else:
            characteristics.append("kepadatan rendah")
        
        if income_proxy >= 6000000:
            characteristics.append("daya beli tinggi")
        elif income_proxy >= 4000000:
            characteristics.append("daya beli menengah")
        else:
            characteristics.append("daya beli terbatas")
        
        if competitor_count <= 2:
            characteristics.append("kompetisi rendah")
        elif competitor_count <= 5:
            characteristics.append("kompetisi sedang")
        else:
            characteristics.append("kompetisi tinggi")
        
        # Create description
        char_text = ", ".join(characteristics)
        
        if score >= 80:
            return f"Area prospektif dengan {char_text}"
        elif score >= 60:
            return f"Area potensial dengan {char_text}"
        elif score >= 40:
            return f"Area standar dengan {char_text}"
        else:
            return f"Area kurang prospektif dengan {char_text}"


async def run_background_precomputation():
    """
    Background task to precompute scores for all hexagons.
    This should be run periodically (e.g., daily) to keep data fresh.
    """
    logger.info("Starting background score precomputation")
    
    try:
        db = SessionLocal()
        
        # Precompute for all supported cities
        cities = ["surabaya"]  # Add more cities as needed
        
        for city in cities:
            logger.info(f"Precomputing scores for {city}")
            stats = HeatmapService.precompute_all_scores(db, city, force_refresh=False)
            logger.info(f"Completed precomputation for {city}: {stats}")
        
        db.close()
        logger.info("Background precomputation completed successfully")
        
    except Exception as e:
        logger.error(f"Background precomputation failed: {str(e)}")
        raise