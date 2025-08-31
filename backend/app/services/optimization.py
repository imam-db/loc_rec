"""
Location optimization and comparison services for multi-branch planning and location analysis.

This module provides algorithms for:
- Comparing multiple locations side-by-side
- Optimizing multi-branch placement with distance constraints
- Generating business recommendations based on budget and location
"""

from typing import List, Dict, Tuple, Optional, Any
from datetime import datetime
import math
import h3
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from app.models.geo import GeoHexFeature, HexScore
from app.services.scoring import ScoringEngine
from app.schemas.location import (
    LocationInput, LocationComparison, ComparisonResponse,
    MultiBranchRequest, BranchLocation, MultiBranchResponse,
    BusinessRecommendationRequest, BusinessRecommendation, BusinessRecommendationResponse,
    ScoreFactor
)
from app.core.exceptions import InvalidLocationError, DataUnavailableError, ValidationError


class OptimizationService:
    """Service for location optimization and comparison operations."""
    
    # Business category startup costs and revenue estimates (in IDR)
    BUSINESS_ESTIMATES = {
        "coffee_shop": {
            "name": "Kedai Kopi",
            "startup_cost_range": (40_000_000, 80_000_000),
            "monthly_revenue_range": (10_000_000, 25_000_000),
            "roi_months": (6, 12),
            "market_demand": "high",
            "success_factors": [
                "Lokasi dengan lalu lintas tinggi",
                "Kualitas kopi dan pelayanan",
                "Suasana yang nyaman",
                "Target pasar anak muda dan pekerja"
            ],
            "risks": [
                "Persaingan tinggi dengan coffee shop lain",
                "Ketergantungan pada tren dan musim",
                "Biaya bahan baku yang fluktuatif"
            ],
            "location_requirements": "Area dengan kepadatan pekerja kantoran atau mahasiswa tinggi"
        },
        "restaurant": {
            "name": "Restoran",
            "startup_cost_range": (60_000_000, 150_000_000),
            "monthly_revenue_range": (15_000_000, 40_000_000),
            "roi_months": (8, 15),
            "market_demand": "high",
            "success_factors": [
                "Menu yang sesuai selera lokal",
                "Kualitas makanan konsisten",
                "Lokasi strategis dan mudah diakses",
                "Pelayanan yang baik"
            ],
            "risks": [
                "Persaingan ketat dengan restoran lain",
                "Biaya operasional tinggi",
                "Regulasi kesehatan dan kebersihan"
            ],
            "location_requirements": "Area komersial dengan akses mudah dan parkir memadai"
        },
        "laundry": {
            "name": "Laundry",
            "startup_cost_range": (25_000_000, 60_000_000),
            "monthly_revenue_range": (8_000_000, 20_000_000),
            "roi_months": (8, 18),
            "market_demand": "medium",
            "success_factors": [
                "Lokasi dekat area residensial",
                "Harga kompetitif",
                "Kualitas pencucian baik",
                "Waktu pengerjaan cepat"
            ],
            "risks": [
                "Persaingan dengan laundry rumahan",
                "Ketergantungan pada cuaca",
                "Biaya listrik dan air tinggi"
            ],
            "location_requirements": "Area residensial dengan kepadatan penduduk menengah ke atas"
        },
        "barbershop": {
            "name": "Barbershop",
            "startup_cost_range": (15_000_000, 40_000_000),
            "monthly_revenue_range": (6_000_000, 15_000_000),
            "roi_months": (6, 12),
            "market_demand": "medium",
            "success_factors": [
                "Skill tukang cukur yang baik",
                "Lokasi mudah diakses",
                "Harga terjangkau",
                "Pelayanan ramah"
            ],
            "risks": [
                "Persaingan dengan salon dan barbershop lain",
                "Tren gaya rambut yang berubah",
                "Ketergantungan pada skill personal"
            ],
            "location_requirements": "Area dengan lalu lintas pejalan kaki yang cukup"
        },
        "fried_chicken": {
            "name": "Ayam Goreng",
            "startup_cost_range": (30_000_000, 70_000_000),
            "monthly_revenue_range": (12_000_000, 30_000_000),
            "roi_months": (6, 10),
            "market_demand": "high",
            "success_factors": [
                "Rasa yang khas dan enak",
                "Harga terjangkau",
                "Lokasi strategis",
                "Porsi yang memuaskan"
            ],
            "risks": [
                "Persaingan dengan franchise besar",
                "Fluktuasi harga ayam",
                "Standar kebersihan dan kesehatan"
            ],
            "location_requirements": "Area dengan lalu lintas tinggi dan akses mudah"
        }
    }
    
    @classmethod
    def compare_locations(
        cls,
        locations: List[LocationInput],
        category: str,
        db: Session
    ) -> ComparisonResponse:
        """
        Compare multiple locations for a specific business category.
        
        Args:
            locations: List of locations to compare (max 3)
            category: Business category to analyze
            db: Database session
            
        Returns:
            ComparisonResponse with detailed comparison
        """
        if len(locations) < 2:
            from app.core.exceptions import ValidationError
            raise ValidationError("At least 2 locations required for comparison", "locations")
        
        if len(locations) > 3:
            from app.core.exceptions import ValidationError
            raise ValidationError("Maximum 3 locations allowed for comparison", "locations")
        
        comparisons = []
        best_score = 0
        best_location = locations[0]
        
        scoring_engine = ScoringEngine()
        
        for location in locations:
            # Convert to H3 hex
            h3_id = h3.geo_to_h3(location.lat, location.lon, 8)
            
            # Get hex features
            hex_features = db.query(GeoHexFeature).filter(
                GeoHexFeature.h3_id == h3_id
            ).first()
            
            if not hex_features:
                raise DataUnavailableError(
                    f"No data available for location ({location.lat}, {location.lon})",
                    h3_id
                )
            
            # Calculate score and factors
            score = scoring_engine.calculate_score(hex_features, category)
            factors = scoring_engine.calculate_factors(hex_features, category)
            confidence = scoring_engine.calculate_confidence(hex_features, category)
            
            # Generate pros and cons
            pros, cons = cls._generate_pros_cons(factors, hex_features)
            
            # Generate location-specific recommendation
            recommendation = cls._generate_location_recommendation(
                score, factors, category, location.name or f"Location {len(comparisons) + 1}"
            )
            
            comparison = LocationComparison(
                location=location,
                score=int(score),
                h3_id=h3_id,
                factors=factors,
                pros=pros,
                cons=cons,
                recommendation=recommendation,
                confidence=confidence
            )
            
            comparisons.append(comparison)
            
            # Track best location
            if score > best_score:
                best_score = score
                best_location = location
        
        # Generate overall summary
        summary = cls._generate_comparison_summary(comparisons, category)
        
        return ComparisonResponse(
            category=category,
            locations=comparisons,
            best_location=best_location,
            summary=summary,
            generated_at=datetime.utcnow().isoformat()
        )
    
    @classmethod
    def optimize_multi_branch(
        cls,
        request: MultiBranchRequest,
        db: Session
    ) -> MultiBranchResponse:
        """
        Optimize placement of multiple branches with distance constraints.
        
        Args:
            request: Multi-branch optimization request
            db: Database session
            
        Returns:
            MultiBranchResponse with optimized branch locations
        """
        # Get all available locations in the city above threshold
        available_hexes = db.query(HexScore, GeoHexFeature).join(
            GeoHexFeature, HexScore.h3_id == GeoHexFeature.h3_id
        ).filter(
            and_(
                GeoHexFeature.city == request.city.lower(),
                HexScore.category == request.category,
                HexScore.score >= request.min_score_threshold
            )
        ).order_by(HexScore.score.desc()).all()
        
        if not available_hexes:
            raise DataUnavailableError(
                f"No suitable locations found in {request.city} for {request.category}"
            )
        
        # Apply greedy optimization algorithm
        selected_branches = []
        remaining_hexes = [(hex_score, hex_feature) for hex_score, hex_feature in available_hexes]
        
        # Select first branch (highest scoring)
        if remaining_hexes:
            best_hex_score, best_hex_feature = remaining_hexes[0]
            lat, lon = h3.h3_to_geo(best_hex_score.h3_id)
            
            branch = BranchLocation(
                branch_number=1,
                lat=lat,
                lon=lon,
                h3_id=best_hex_score.h3_id,
                score=best_hex_score.score,
                confidence=best_hex_score.confidence,
                area_name=f"Area {best_hex_score.h3_id[:8]}",
                reasoning="Lokasi dengan skor tertinggi di kota ini",
                distance_to_nearest=None
            )
            selected_branches.append(branch)
            remaining_hexes.remove((best_hex_score, best_hex_feature))
        
        # Select subsequent branches with distance constraints
        while len(selected_branches) < request.branch_count and remaining_hexes:
            best_candidate = None
            best_score = 0
            
            for hex_score, hex_feature in remaining_hexes:
                candidate_lat, candidate_lon = h3.h3_to_geo(hex_score.h3_id)
                
                # Check distance to all existing branches
                min_distance = float('inf')
                for existing_branch in selected_branches:
                    distance = cls._calculate_distance(
                        candidate_lat, candidate_lon,
                        existing_branch.lat, existing_branch.lon
                    )
                    min_distance = min(min_distance, distance)
                
                # If distance constraint is satisfied and score is good
                if min_distance >= request.min_distance_km and hex_score.score > best_score:
                    best_score = hex_score.score
                    best_candidate = (hex_score, hex_feature, min_distance)
            
            if best_candidate:
                hex_score, hex_feature, min_distance = best_candidate
                lat, lon = h3.h3_to_geo(hex_score.h3_id)
                
                branch = BranchLocation(
                    branch_number=len(selected_branches) + 1,
                    lat=lat,
                    lon=lon,
                    h3_id=hex_score.h3_id,
                    score=hex_score.score,
                    confidence=hex_score.confidence,
                    area_name=f"Area {hex_score.h3_id[:8]}",
                    reasoning=f"Skor tinggi ({hex_score.score:.1f}) dengan jarak optimal {min_distance:.1f}km dari cabang terdekat",
                    distance_to_nearest=min_distance
                )
                selected_branches.append(branch)
                remaining_hexes.remove((hex_score, hex_feature))
            else:
                # No more suitable locations found
                break
        
        # Calculate overall coverage score
        total_coverage_score = sum(branch.score for branch in selected_branches) / len(selected_branches) if selected_branches else 0
        
        # Generate optimization summary
        optimization_summary = cls._generate_optimization_summary(
            request.branch_count, len(selected_branches), total_coverage_score
        )
        
        return MultiBranchResponse(
            category=request.category,
            requested_branches=request.branch_count,
            recommended_branches=selected_branches,
            total_coverage_score=total_coverage_score,
            optimization_summary=optimization_summary,
            constraints_applied={
                "min_distance_km": request.min_distance_km,
                "min_score_threshold": request.min_score_threshold,
                "city": request.city
            },
            generated_at=datetime.utcnow().isoformat()
        )
    
    @classmethod
    def recommend_business_categories(
        cls,
        request: BusinessRecommendationRequest,
        db: Session
    ) -> BusinessRecommendationResponse:
        """
        Recommend business categories based on budget and optional location.
        
        Args:
            request: Business recommendation request
            db: Database session
            
        Returns:
            BusinessRecommendationResponse with suitable business categories
        """
        # Categorize budget
        budget_category = cls._categorize_budget(request.budget)
        
        # Get location-specific data if coordinates provided
        location_specific = request.lat is not None and request.lon is not None
        location_scores = {}
        
        if location_specific:
            h3_id = h3.geo_to_h3(request.lat, request.lon, 8)
            hex_features = db.query(GeoHexFeature).filter(
                GeoHexFeature.h3_id == h3_id
            ).first()
            
            if hex_features:
                scoring_engine = ScoringEngine()
                for category in cls.BUSINESS_ESTIMATES.keys():
                    try:
                        score = scoring_engine.calculate_score(hex_features, category)
                        location_scores[category] = score
                    except:
                        location_scores[category] = 50.0  # Default score
        
        # Generate recommendations for each business category
        recommendations = []
        for category, estimates in cls.BUSINESS_ESTIMATES.items():
            # Calculate suitability based on budget and location
            suitability_score = cls._calculate_business_suitability(
                category, request.budget, location_scores.get(category)
            )
            
            # Get cost estimates based on budget
            startup_cost = cls._estimate_startup_cost(category, request.budget)
            monthly_revenue = cls._estimate_monthly_revenue(category, request.budget, location_scores.get(category))
            roi_months = max(1, int(startup_cost / monthly_revenue)) if monthly_revenue > 0 else 12
            
            recommendation = BusinessRecommendation(
                category=category,
                category_name=estimates["name"],
                suitability_score=suitability_score,
                estimated_startup_cost=startup_cost,
                estimated_monthly_revenue=monthly_revenue,
                roi_months=roi_months,
                market_demand=estimates["market_demand"],
                success_factors=estimates["success_factors"],
                risks=estimates["risks"],
                location_requirements=estimates["location_requirements"]
            )
            recommendations.append(recommendation)
        
        # Sort by suitability score
        recommendations.sort(key=lambda x: x.suitability_score, reverse=True)
        
        # Generate general advice
        general_advice = cls._generate_budget_advice(request.budget, budget_category)
        
        return BusinessRecommendationResponse(
            budget=request.budget,
            budget_category=budget_category,
            city=request.city,
            location_specific=location_specific,
            recommendations=recommendations,
            general_advice=general_advice,
            generated_at=datetime.utcnow().isoformat()
        )
    
    @staticmethod
    def _calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points using Haversine formula."""
        R = 6371  # Earth's radius in kilometers
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = (math.sin(delta_lat / 2) ** 2 +
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c
    
    @staticmethod
    def _generate_pros_cons(factors: List[ScoreFactor], hex_features: GeoHexFeature) -> Tuple[List[str], List[str]]:
        """Generate pros and cons based on scoring factors."""
        pros = []
        cons = []
        
        for factor in factors:
            if factor.impact == "positive" and factor.score > 60:
                pros.append(factor.description)
            elif factor.impact == "negative" or factor.score < 40:
                cons.append(factor.description)
        
        # Ensure we have at least some pros/cons
        if not pros:
            pros.append("Lokasi memiliki potensi dasar untuk usaha")
        if not cons:
            cons.append("Perlu analisis lebih detail untuk risiko spesifik")
        
        return pros, cons
    
    @staticmethod
    def _generate_location_recommendation(
        score: float, factors: List[ScoreFactor], category: str, location_name: str
    ) -> str:
        """Generate specific recommendation for a location."""
        if score >= 80:
            return f"{location_name} sangat direkomendasikan untuk {category} dengan potensi keuntungan tinggi"
        elif score >= 60:
            return f"{location_name} cukup baik untuk {category}, pertimbangkan strategi pemasaran yang tepat"
        elif score >= 40:
            return f"{location_name} memiliki potensi sedang, perlu evaluasi lebih mendalam sebelum memutuskan"
        else:
            return f"{location_name} kurang ideal untuk {category}, pertimbangkan lokasi alternatif"
    
    @staticmethod
    def _generate_comparison_summary(comparisons: List[LocationComparison], category: str) -> str:
        """Generate overall comparison summary."""
        best_location = max(comparisons, key=lambda x: x.score)
        score_diff = best_location.score - min(comparisons, key=lambda x: x.score).score
        
        if score_diff > 20:
            return f"Terdapat perbedaan signifikan antar lokasi. {best_location.location.name or 'Lokasi terbaik'} unggul dengan skor {best_location.score}"
        elif score_diff > 10:
            return f"Lokasi memiliki potensi yang cukup berbeda. {best_location.location.name or 'Lokasi terbaik'} sedikit lebih unggul"
        else:
            return f"Semua lokasi memiliki potensi yang relatif setara. Pertimbangkan faktor lain seperti harga sewa dan aksesibilitas"
    
    @staticmethod
    def _generate_optimization_summary(requested: int, achieved: int, avg_score: float) -> str:
        """Generate multi-branch optimization summary."""
        if achieved == requested:
            return f"Berhasil menempatkan {achieved} cabang dengan skor rata-rata {avg_score:.1f}. Distribusi optimal tercapai."
        elif achieved > 0:
            return f"Berhasil menempatkan {achieved} dari {requested} cabang yang diminta. Lokasi yang dipilih memiliki skor rata-rata {avg_score:.1f}."
        else:
            return "Tidak dapat menemukan lokasi yang memenuhi kriteria minimum. Pertimbangkan untuk menurunkan threshold skor atau memperbesar jarak minimum."
    
    @staticmethod
    def _categorize_budget(budget: int) -> str:
        """Categorize budget into low/medium/high."""
        if budget < 50_000_000:
            return "low"
        elif budget < 200_000_000:
            return "medium"
        else:
            return "high"
    
    @staticmethod
    def _calculate_business_suitability(category: str, budget: int, location_score: Optional[float] = None) -> float:
        """Calculate how suitable a business category is for the given budget and location."""
        estimates = OptimizationService.BUSINESS_ESTIMATES[category]
        min_cost, max_cost = estimates["startup_cost_range"]
        
        # Budget suitability (0-100)
        if budget < min_cost:
            budget_score = max(0, (budget / min_cost) * 50)  # Partial score if under minimum
        elif budget <= max_cost:
            budget_score = 50 + ((budget - min_cost) / (max_cost - min_cost)) * 30  # 50-80 range
        else:
            budget_score = 80 + min(20, (budget - max_cost) / max_cost * 20)  # 80-100 range
        
        # Location suitability (if provided)
        location_score = location_score or 60.0  # Default neutral score
        
        # Market demand factor
        demand_multiplier = {"high": 1.1, "medium": 1.0, "low": 0.9}[estimates["market_demand"]]
        
        # Combined suitability
        suitability = (budget_score * 0.6 + location_score * 0.4) * demand_multiplier
        
        return min(100, max(0, suitability))
    
    @staticmethod
    def _estimate_startup_cost(category: str, budget: int) -> int:
        """Estimate realistic startup cost based on budget and category."""
        estimates = OptimizationService.BUSINESS_ESTIMATES[category]
        min_cost, max_cost = estimates["startup_cost_range"]
        
        # Use 70-80% of budget, but within category range
        target_cost = int(budget * 0.75)
        return max(min_cost, min(max_cost, target_cost))
    
    @staticmethod
    def _estimate_monthly_revenue(category: str, budget: int, location_score: Optional[float] = None) -> int:
        """Estimate monthly revenue based on investment and location quality."""
        estimates = OptimizationService.BUSINESS_ESTIMATES[category]
        min_revenue, max_revenue = estimates["monthly_revenue_range"]
        
        # Base revenue on startup cost
        startup_cost = OptimizationService._estimate_startup_cost(category, budget)
        cost_ratio = startup_cost / estimates["startup_cost_range"][1]
        
        base_revenue = min_revenue + (max_revenue - min_revenue) * cost_ratio
        
        # Adjust for location quality
        if location_score:
            location_multiplier = 0.7 + (location_score / 100) * 0.6  # 0.7 to 1.3 range
            base_revenue *= location_multiplier
        
        return int(base_revenue)
    
    @staticmethod
    def _generate_budget_advice(budget: int, budget_category: str) -> str:
        """Generate general advice based on budget category."""
        if budget_category == "low":
            return "Dengan budget terbatas, fokus pada bisnis dengan modal kecil dan ROI cepat. Pertimbangkan untuk memulai dengan skala kecil dan berkembang bertahap."
        elif budget_category == "medium":
            return "Budget Anda cukup untuk memulai bisnis dengan prospek baik. Pilih lokasi strategis dan fokus pada kualitas produk/layanan untuk membangun reputasi."
        else:
            return "Dengan budget besar, Anda dapat memilih bisnis dengan potensi revenue tinggi. Pertimbangkan untuk membuka di beberapa lokasi atau investasi pada kualitas premium."