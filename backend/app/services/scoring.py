"""
Core scoring algorithm and business logic for location intelligence.

This module implements the ScoringEngine class that calculates business prospect scores
for different location and business category combinations based on demographic,
economic, and competitive factors.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import math

from app.models.geo import GeoHexFeature


class BusinessCategory(str, Enum):
    """Supported business categories with their identifiers."""
    COFFEE_SHOP = "coffee_shop"
    RESTAURANT = "restaurant"
    LAUNDRY = "laundry"
    BARBERSHOP = "barbershop"
    FRIED_CHICKEN = "fried_chicken"


@dataclass
class ScoreFactor:
    """Individual scoring factor with its contribution to the final score."""
    name: str
    value: str
    score: float  # 0-100 scale
    description: str
    impact: str  # "positive", "negative", "neutral"


@dataclass
class LocationScore:
    """Complete location scoring result."""
    score: int  # Final score 0-100
    h3_id: str
    factors: List[ScoreFactor]
    recommendation: str
    confidence: float  # 0-1 scale


class ScoringEngine:
    """
    Core scoring engine that calculates business prospect scores based on
    demographic, economic, and competitive factors.
    """
    
    # Business category scoring weights
    CATEGORY_WEIGHTS = {
        BusinessCategory.COFFEE_SHOP: {
            "population": 0.25,
            "income": 0.30,
            "competition": 0.25,
            "accessibility": 0.15,
            "risk": 0.05
        },
        BusinessCategory.RESTAURANT: {
            "population": 0.30,
            "income": 0.25,
            "competition": 0.25,
            "accessibility": 0.15,
            "risk": 0.05
        },
        BusinessCategory.LAUNDRY: {
            "population": 0.35,
            "income": 0.20,
            "competition": 0.20,
            "accessibility": 0.20,
            "risk": 0.05
        },
        BusinessCategory.BARBERSHOP: {
            "population": 0.30,
            "income": 0.25,
            "competition": 0.25,
            "accessibility": 0.15,
            "risk": 0.05
        },
        BusinessCategory.FRIED_CHICKEN: {
            "population": 0.35,
            "income": 0.20,
            "competition": 0.25,
            "accessibility": 0.15,
            "risk": 0.05
        }
    }
    
    # Normalization ranges for different factors (min, max values for Surabaya)
    NORMALIZATION_RANGES = {
        "pop_density": (1000, 20000),  # people per km²
        "income_proxy": (2500000, 12000000),  # IDR per month
        "competitor_count": (0, 15),  # number of competitors
        "accessibility_score": (0, 10),  # 0-10 scale
        "risk_score": (0, 10)  # 0-10 scale (lower is better)
    }
    
    @classmethod
    def calculate_score(
        cls, 
        features: GeoHexFeature, 
        category: BusinessCategory
    ) -> LocationScore:
        """
        Calculate the overall business prospect score for a location and category.
        
        Args:
            features: Geographic and demographic features of the location
            category: Business category to score for
            
        Returns:
            LocationScore with final score, factors, and recommendation
        """
        # Get category-specific weights
        weights = cls.CATEGORY_WEIGHTS[category]
        
        # Calculate individual factor scores
        factors = cls.calculate_factors(features, category)
        
        # Calculate weighted final score
        weighted_score = 0.0
        factor_weight_mapping = {
            "Population Density": "population",
            "Income Level": "income", 
            "Competition Level": "competition",
            "Accessibility": "accessibility",
            "Risk Level": "risk"
        }
        
        for factor in factors:
            weight_key = factor_weight_mapping.get(factor.name, "")
            factor_weight = weights.get(weight_key, 0)
            weighted_score += factor.score * factor_weight
        
        # Normalize to 0-100 scale and round to integer
        final_score = max(0, min(100, int(round(weighted_score))))
        
        # Calculate confidence based on data quality and factor consistency
        confidence = cls.calculate_confidence(factors, features)
        
        # Generate recommendation text
        recommendation = cls.generate_recommendation(final_score, factors, category)
        
        return LocationScore(
            score=final_score,
            h3_id=features.h3_id,
            factors=factors,
            recommendation=recommendation,
            confidence=confidence
        )
    
    @classmethod
    def calculate_factors(
        cls, 
        features: GeoHexFeature, 
        category: BusinessCategory
    ) -> List[ScoreFactor]:
        """
        Calculate individual scoring factors for the location.
        
        Args:
            features: Geographic and demographic features
            category: Business category for context-specific scoring
            
        Returns:
            List of ScoreFactor objects with individual scores and descriptions
        """
        factors = []
        
        # Population density factor
        pop_score = cls._normalize_value(
            features.pop_density, 
            cls.NORMALIZATION_RANGES["pop_density"]
        ) * 100
        
        pop_impact = "positive" if pop_score > 60 else "neutral" if pop_score > 30 else "negative"
        factors.append(ScoreFactor(
            name="Population Density",
            value=f"{features.pop_density:,} people/km²",
            score=pop_score,
            description=cls._get_population_description(features.pop_density, category),
            impact=pop_impact
        ))
        
        # Income proxy factor
        income_score = cls._normalize_value(
            features.income_proxy,
            cls.NORMALIZATION_RANGES["income_proxy"]
        ) * 100
        
        income_impact = "positive" if income_score > 60 else "neutral" if income_score > 30 else "negative"
        factors.append(ScoreFactor(
            name="Income Level",
            value=f"Rp {features.income_proxy:,}/month",
            score=income_score,
            description=cls._get_income_description(features.income_proxy, category),
            impact=income_impact
        ))
        
        # Competition factor (inverse scoring - fewer competitors is better)
        competition_normalized = cls._normalize_value(
            features.competitor_count,
            cls.NORMALIZATION_RANGES["competitor_count"]
        )
        competition_score = (1 - competition_normalized) * 100  # Invert the score
        
        competition_impact = "positive" if competition_score > 60 else "neutral" if competition_score > 30 else "negative"
        factors.append(ScoreFactor(
            name="Competition Level",
            value=f"{features.competitor_count} competitors nearby",
            score=competition_score,
            description=cls._get_competition_description(features.competitor_count, category),
            impact=competition_impact
        ))
        
        # Accessibility factor
        accessibility_score = cls._normalize_value(
            features.accessibility_score,
            cls.NORMALIZATION_RANGES["accessibility_score"]
        ) * 100
        
        accessibility_impact = "positive" if accessibility_score > 60 else "neutral" if accessibility_score > 30 else "negative"
        factors.append(ScoreFactor(
            name="Accessibility",
            value=f"{features.accessibility_score:.1f}/10",
            score=accessibility_score,
            description=cls._get_accessibility_description(features.accessibility_score),
            impact=accessibility_impact
        ))
        
        # Risk factor (inverse scoring - lower risk is better)
        risk_normalized = cls._normalize_value(
            features.risk_score,
            cls.NORMALIZATION_RANGES["risk_score"]
        )
        risk_score = (1 - risk_normalized) * 100  # Invert the score
        
        risk_impact = "positive" if risk_score > 60 else "neutral" if risk_score > 30 else "negative"
        factors.append(ScoreFactor(
            name="Risk Level",
            value=f"{features.risk_score:.1f}/10",
            score=risk_score,
            description=cls._get_risk_description(features.risk_score),
            impact=risk_impact
        ))
        
        return factors
    
    @classmethod
    def calculate_confidence(
        cls, 
        factors: List[ScoreFactor], 
        features: GeoHexFeature
    ) -> float:
        """
        Calculate confidence level based on data quality and factor consistency.
        
        Args:
            factors: List of calculated scoring factors
            features: Original feature data
            
        Returns:
            Confidence level between 0 and 1
        """
        # Base confidence starts at 0.8
        confidence = 0.8
        
        # Check for data completeness
        if features.pop_density <= 0:
            confidence -= 0.2
        if features.income_proxy <= 0:
            confidence -= 0.2
        if features.accessibility_score <= 0:
            confidence -= 0.1
        
        # Check for factor consistency (if most factors agree on direction)
        positive_factors = sum(1 for f in factors if f.impact == "positive")
        negative_factors = sum(1 for f in factors if f.impact == "negative")
        total_factors = len(factors)
        
        # Higher confidence if factors are consistent
        if positive_factors >= total_factors * 0.7:  # 70% positive
            confidence += 0.1
        elif negative_factors >= total_factors * 0.7:  # 70% negative
            confidence += 0.1
        elif abs(positive_factors - negative_factors) <= 1:  # Mixed but balanced
            confidence -= 0.1
        
        # Ensure confidence stays within bounds
        return max(0.0, min(1.0, confidence))
    
    @classmethod
    def generate_recommendation(
        cls, 
        score: int, 
        factors: List[ScoreFactor], 
        category: BusinessCategory
    ) -> str:
        """
        Generate human-readable recommendation based on score and factors.
        
        Args:
            score: Final calculated score (0-100)
            factors: List of scoring factors
            category: Business category
            
        Returns:
            Recommendation text in Indonesian
        """
        category_names = {
            BusinessCategory.COFFEE_SHOP: "kedai kopi",
            BusinessCategory.RESTAURANT: "restoran",
            BusinessCategory.LAUNDRY: "laundry",
            BusinessCategory.BARBERSHOP: "barbershop",
            BusinessCategory.FRIED_CHICKEN: "ayam goreng"
        }
        
        business_name = category_names.get(category, "usaha")
        
        if score >= 80:
            return f"Lokasi sangat prospektif untuk {business_name}. Area ini memiliki kondisi yang sangat mendukung kesuksesan usaha."
        elif score >= 60:
            return f"Lokasi cukup baik untuk {business_name}. Pertimbangkan faktor-faktor pendukung sebelum memutuskan."
        elif score >= 40:
            return f"Lokasi memiliki potensi sedang untuk {business_name}. Perlu strategi khusus untuk mengoptimalkan peluang."
        else:
            return f"Lokasi kurang prospektif untuk {business_name}. Pertimbangkan lokasi alternatif atau kategori usaha lain."
    
    @staticmethod
    def _normalize_value(value: float, range_tuple: Tuple[float, float]) -> float:
        """
        Normalize a value to 0-1 scale based on min-max range.
        
        Args:
            value: Value to normalize
            range_tuple: (min_value, max_value) for normalization
            
        Returns:
            Normalized value between 0 and 1
        """
        min_val, max_val = range_tuple
        if max_val == min_val:
            return 0.5  # Default to middle if no range
        
        normalized = (value - min_val) / (max_val - min_val)
        return max(0.0, min(1.0, normalized))
    
    @staticmethod
    def _get_population_description(pop_density: int, category: BusinessCategory) -> str:
        """Generate description for population density factor."""
        if pop_density >= 15000:
            return "Kepadatan penduduk sangat tinggi, target market besar"
        elif pop_density >= 8000:
            return "Kepadatan penduduk tinggi, cukup banyak calon pelanggan"
        elif pop_density >= 3000:
            return "Kepadatan penduduk sedang, target market terbatas"
        else:
            return "Kepadatan penduduk rendah, sedikit calon pelanggan"
    
    @staticmethod
    def _get_income_description(income_proxy: int, category: BusinessCategory) -> str:
        """Generate description for income level factor."""
        if income_proxy >= 8000000:
            return "Tingkat pendapatan tinggi, daya beli kuat"
        elif income_proxy >= 5000000:
            return "Tingkat pendapatan menengah atas, daya beli cukup baik"
        elif income_proxy >= 3000000:
            return "Tingkat pendapatan menengah, daya beli standar"
        else:
            return "Tingkat pendapatan rendah, daya beli terbatas"
    
    @staticmethod
    def _get_competition_description(competitor_count: int, category: BusinessCategory) -> str:
        """Generate description for competition level factor."""
        if competitor_count == 0:
            return "Tidak ada kompetitor langsung, peluang monopoli lokal"
        elif competitor_count <= 2:
            return "Kompetisi rendah, masih ada ruang untuk berkembang"
        elif competitor_count <= 5:
            return "Kompetisi sedang, perlu diferensiasi produk/layanan"
        else:
            return "Kompetisi tinggi, pasar sudah jenuh"
    
    @staticmethod
    def _get_accessibility_description(accessibility_score: float) -> str:
        """Generate description for accessibility factor."""
        if accessibility_score >= 8.0:
            return "Akses transportasi sangat baik, mudah dijangkau"
        elif accessibility_score >= 6.0:
            return "Akses transportasi baik, cukup mudah dijangkau"
        elif accessibility_score >= 4.0:
            return "Akses transportasi sedang, agak sulit dijangkau"
        else:
            return "Akses transportasi buruk, sulit dijangkau"
    
    @staticmethod
    def _get_risk_description(risk_score: float) -> str:
        """Generate description for risk level factor."""
        if risk_score <= 2.0:
            return "Tingkat risiko rendah, area aman untuk usaha"
        elif risk_score <= 4.0:
            return "Tingkat risiko sedang, perlu kewaspadaan normal"
        elif risk_score <= 6.0:
            return "Tingkat risiko cukup tinggi, perlu perhatian khusus"
        else:
            return "Tingkat risiko tinggi, area berisiko untuk usaha"