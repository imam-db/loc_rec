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
import h3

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
            func.lower(GeoHexFeature.city) == city.lower()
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
                    
                    # Calculate new score and factors separately
                    score = ScoringEngine.calculate_score(hex_feature, category)
                    factors = ScoringEngine.calculate_factors(hex_feature, category)
                    recommendation = ScoringEngine.generate_recommendation(score, factors, category)
                    
                    # Calculate confidence based on data quality
                    confidence = cls._calculate_confidence(hex_feature)
                    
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
                            for factor in factors
                        ],
                        "recommendation": recommendation
                    }
                    
                    if existing_score:
                        # Update existing score
                        existing_score.score = score
                        existing_score.factors = factors_data
                        existing_score.confidence = confidence
                        existing_score.created_at = datetime.utcnow()
                        stats["updated"] += 1
                    else:
                        # Create new score
                        new_score = HexScore(
                            h3_id=hex_feature.h3_id,
                            category=category.value,
                            score=score,
                            factors=factors_data,
                            confidence=confidence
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
        try:
            logger.info(f"Getting heatmap data for city={city}, category={category}, min_score={min_score}, limit={limit}")
            
            # Temporary fix: Skip geometry column to avoid PostGIS dependency
            query = db.query(
                HexScore.h3_id,
                HexScore.score,
                HexScore.confidence,
                GeoHexFeature.pop_density,
                GeoHexFeature.income_proxy,
                GeoHexFeature.area_name,
                GeoHexFeature.competitor_count
            ).join(
                GeoHexFeature, HexScore.h3_id == GeoHexFeature.h3_id
            ).filter(
                and_(
                    func.lower(GeoHexFeature.city) == city.lower(),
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
            logger.info(f"Found {len(results)} results for heatmap data query")
            
            if not results:
                logger.warning(f"No heatmap data found for city={city}, category={category}")
                return []
            
            # Convert to list of dictionaries
            heatmap_data = []
            for result in results:
                try:
                    # Convert H3 ID to coordinates
                    lat, lon = h3.h3_to_geo(result.h3_id)
                    logger.debug(f"Converted H3 ID {result.h3_id} to lat={lat}, lon={lon}")
                except Exception as h3_error:
                    logger.error(f"Failed to convert H3 ID {result.h3_id} to coordinates: {str(h3_error)}")
                    # Use default coordinates if conversion fails
                    lat, lon = 0.0, 0.0
                
                heatmap_data.append({
                    "h3_id": result.h3_id,
                    "score": result.score,
                    "confidence": result.confidence,
                    "geometry": None,  # Temporary: Skip geometry due to PostGIS dependency
                    "pop_density": result.pop_density,
                    "income_proxy": result.income_proxy,
                    "area_name": result.area_name or f"Area {result.h3_id[:8]}",
                    "competitor_count": result.competitor_count or 0,
                    "lat": lat,
                    "lon": lon
                })
            
            logger.info(f"Successfully processed {len(heatmap_data)} heatmap data points")
            return heatmap_data
            
        except Exception as e:
            logger.error(f"Error in get_heatmap_data: {str(e)}")
            raise e
    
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
        try:
            logger.info(f"Getting top areas for city={city}, category={category}, limit={limit}")
            
            results = db.query(
                HexScore.h3_id,
                HexScore.score,
                HexScore.confidence,
                HexScore.factors,
                GeoHexFeature.pop_density,
                GeoHexFeature.income_proxy,
                GeoHexFeature.competitor_count,
                GeoHexFeature.area_name
            ).join(
                GeoHexFeature, HexScore.h3_id == GeoHexFeature.h3_id
            ).filter(
                and_(
                    func.lower(GeoHexFeature.city) == city.lower(),
                    HexScore.category == category
                )
            ).order_by(desc(HexScore.score)).limit(limit).all()
            
            logger.info(f"Found {len(results)} results for top areas query")
            
            if not results:
                logger.warning(f"No results found for city={city}, category={category}")
                return []
            
            top_areas = []
            for i, result in enumerate(results, 1):
                try:
                    # Generate area description based on characteristics
                    description = cls._generate_area_description(
                        result.pop_density,
                        result.income_proxy,
                        result.competitor_count,
                        result.score
                    )
                    
                    # Convert H3 ID to coordinates with error handling
                    try:
                        lat, lon = h3.h3_to_geo(result.h3_id)
                        logger.debug(f"Converted H3 ID {result.h3_id} to lat={lat}, lon={lon}")
                    except Exception as h3_error:
                        logger.error(f"Failed to convert H3 ID {result.h3_id} to coordinates: {str(h3_error)}")
                        # Use default coordinates if conversion fails
                        lat, lon = 0.0, 0.0
                    
                    top_areas.append({
                        "rank": i,
                        "h3_id": result.h3_id,
                        "score": result.score,
                        "confidence": result.confidence,
                        "description": description,
                        "area_name": result.area_name or f"Area {result.h3_id[:8]}",  # Use database area name or fallback
                        "pop_density": result.pop_density,
                        "income_proxy": result.income_proxy,
                        "competitor_count": result.competitor_count,
                        "lat": lat,
                        "lon": lon
                    })
                    
                except Exception as area_error:
                    logger.error(f"Error processing area {i} with H3 ID {result.h3_id}: {str(area_error)}")
                    continue
            
            logger.info(f"Successfully processed {len(top_areas)} top areas")
            return top_areas
            
        except Exception as e:
            logger.error(f"Error in get_top_areas: {str(e)}")
            raise e
    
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
                func.lower(GeoHexFeature.city) == city.lower(),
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
                func.lower(GeoHexFeature.city) == city.lower(),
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
        """Generate varied descriptive text for an area based on its characteristics."""
        import random
        
        # Categorize characteristics
        density_level = "tinggi" if pop_density >= 12000 else "sedang" if pop_density >= 6000 else "rendah"
        income_level = "tinggi" if income_proxy >= 6000000 else "menengah" if income_proxy >= 4000000 else "terbatas"
        competition_level = "rendah" if competitor_count <= 2 else "sedang" if competitor_count <= 5 else "tinggi"
        
        # Create varied descriptions based on combinations
        templates = []
        
        if score >= 85:
            if density_level == "tinggi" and income_level == "tinggi":
                templates = [
                    f"Lokasi premium dengan populasi padat ({pop_density:,} jiwa/km²) dan daya beli kuat (Rp {income_proxy:,}). Kompetisi {competition_level}.",
                    f"Area strategis di pusat keramaian dengan target market berkualitas tinggi. Kepadatan {pop_density:,} jiwa/km², kompetisi {competition_level}.",
                    f"Zona bisnis unggulan dengan traffic tinggi dan konsumen berdaya beli kuat. Ideal untuk ekspansi bisnis."
                ]
            elif density_level == "sedang" and competition_level == "rendah":
                templates = [
                    f"Area berkembang dengan peluang besar. Populasi {pop_density:,} jiwa/km², kompetitor minimal ({competitor_count} bisnis).",
                    f"Lokasi strategis dengan ruang pertumbuhan luas. Daya beli {income_level}, persaingan masih terbuka.",
                    f"Zona potensial dengan keseimbangan ideal antara demand dan supply. Peluang market leader."
                ]
            else:
                templates = [
                    f"Area prospektif dengan skor tinggi ({score:.1f}). Kepadatan {density_level}, daya beli {income_level}.",
                    f"Lokasi menjanjikan untuk investasi bisnis. Karakteristik pasar mendukung pertumbuhan.",
                    f"Zona dengan potensi ROI tinggi. Kombinasi faktor demografis sangat menguntungkan."
                ]
        
        elif score >= 70:
            if competition_level == "rendah":
                templates = [
                    f"Area dengan peluang bagus, kompetisi minimal ({competitor_count} pesaing). Populasi {pop_density:,} jiwa/km².",
                    f"Lokasi potensial dengan ruang ekspansi terbuka. Daya beli masyarakat {income_level}.",
                    f"Zona berkembang dengan persaingan sehat. Cocok untuk bisnis baru."
                ]
            elif income_level == "tinggi":
                templates = [
                    f"Area dengan target market premium (Rp {income_proxy:,}). Kepadatan {density_level}, kompetisi {competition_level}.",
                    f"Lokasi strategis dengan konsumen berdaya beli kuat. Potensi margin keuntungan tinggi.",
                    f"Zona bisnis dengan segmen menengah atas. Peluang branding premium."
                ]
            else:
                templates = [
                    f"Area potensial dengan karakteristik seimbang. Kepadatan {density_level}, kompetisi {competition_level}.",
                    f"Lokasi dengan prospek pertumbuhan stabil. Cocok untuk bisnis jangka panjang.",
                    f"Zona dengan potensi berkembang. Investasi dengan risiko terukur."
                ]
        
        elif score >= 55:
            if density_level == "tinggi":
                templates = [
                    f"Area ramai dengan traffic tinggi ({pop_density:,} jiwa/km²). Kompetisi {competition_level}, perlu strategi khusus.",
                    f"Lokasi dengan volume konsumen besar namun persaingan ketat. Butuh diferensiasi produk.",
                    f"Zona padat dengan peluang volume sales tinggi. Margin mungkin tertekan kompetisi."
                ]
            elif competition_level == "tinggi":
                templates = [
                    f"Area dengan banyak kompetitor ({competitor_count} bisnis). Perlu USP kuat untuk bersaing.",
                    f"Lokasi kompetitif dengan market yang sudah mature. Fokus pada service excellence.",
                    f"Zona dengan persaingan sengit. Cocok untuk brand yang sudah established."
                ]
            else:
                templates = [
                    f"Area standar dengan potensi moderat. Kepadatan {density_level}, daya beli {income_level}.",
                    f"Lokasi dengan karakteristik pasar seimbang. Cocok untuk bisnis mainstream.",
                    f"Zona dengan peluang steady growth. Investasi dengan ekspektasi realistis."
                ]
        
        else:
            if income_level == "terbatas":
                templates = [
                    f"Area dengan daya beli terbatas (Rp {income_proxy:,}). Cocok untuk bisnis value-oriented.",
                    f"Lokasi dengan segmen ekonomi menengah bawah. Strategi harga kompetitif diperlukan.",
                    f"Zona dengan konsumen price-sensitive. Fokus pada value for money."
                ]
            elif density_level == "rendah":
                templates = [
                    f"Area dengan populasi terbatas ({pop_density:,} jiwa/km²). Cocok untuk bisnis niche atau specialty.",
                    f"Lokasi dengan traffic rendah namun kompetisi minimal. Peluang untuk market pioneer.",
                    f"Zona dengan kepadatan rendah. Ideal untuk bisnis dengan target market spesifik."
                ]
            else:
                templates = [
                    f"Area dengan tantangan bisnis. Kepadatan {density_level}, kompetisi {competition_level}.",
                    f"Lokasi memerlukan strategi khusus. Potensi ada namun perlu eksekusi tepat.",
                    f"Zona dengan risiko tinggi. Cocok untuk investor berpengalaman."
                ]
        
        # Return random template or fallback
        if templates:
            return random.choice(templates)
        else:
            return f"Area dengan skor {score:.1f}. Kepadatan {density_level}, daya beli {income_level}, kompetisi {competition_level}."
    
    @staticmethod
    def _calculate_confidence(hex_feature: GeoHexFeature) -> float:
        """Calculate confidence score based on data quality and completeness."""
        confidence = 1.0
        
        # Reduce confidence for missing or low-quality data
        if hex_feature.pop_density is None or hex_feature.pop_density <= 0:
            confidence -= 0.2
        
        if hex_feature.income_proxy is None or hex_feature.income_proxy <= 0:
            confidence -= 0.2
        
        if hex_feature.accessibility_score is None or hex_feature.accessibility_score <= 0:
            confidence -= 0.15
        
        if hex_feature.risk_score is None:
            confidence -= 0.1
        
        # Ensure confidence is between 0 and 1
        return max(0.0, min(1.0, confidence))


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