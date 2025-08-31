"""
Tests for location optimization and comparison services.
"""

import pytest
from unittest.mock import Mock, patch
from sqlalchemy.orm import Session

from app.services.optimization import OptimizationService
from app.schemas.location import (
    LocationInput, MultiBranchRequest, BusinessRecommendationRequest
)
from app.core.exceptions import InvalidLocationError, DataUnavailableError, ValidationError


class TestOptimizationService:
    """Test cases for OptimizationService."""
    
    def test_compare_locations_success(self):
        """Test successful location comparison with mocked database."""
        # Setup test data
        locations = [
            LocationInput(lat=-7.282, lon=112.797, name="Location A"),
            LocationInput(lat=-7.285, lon=112.800, name="Location B")
        ]
        
        # Mock hex features
        hex_feature_a = Mock()
        hex_feature_a.h3_id = "test_hex_a"
        hex_feature_a.city = "surabaya"
        hex_feature_a.pop_density = 12000
        hex_feature_a.income_proxy = 6000000
        hex_feature_a.competitor_count = 2
        hex_feature_a.accessibility_score = 8.0
        hex_feature_a.risk_score = 3.0
        
        hex_feature_b = Mock()
        hex_feature_b.h3_id = "test_hex_b"
        hex_feature_b.city = "surabaya"
        hex_feature_b.pop_density = 8000
        hex_feature_b.income_proxy = 4000000
        hex_feature_b.competitor_count = 5
        hex_feature_b.accessibility_score = 6.0
        hex_feature_b.risk_score = 4.0
        
        # Mock database session
        mock_db = Mock()
        mock_db.query.return_value.filter.return_value.first.side_effect = [
            hex_feature_a, hex_feature_b
        ]
        
        # Mock h3.geo_to_h3 to return our test hex IDs
        with patch('h3.geo_to_h3') as mock_h3:
            mock_h3.side_effect = ["test_hex_a", "test_hex_b"]
            
            result = OptimizationService.compare_locations(
                locations=locations,
                category="coffee_shop",
                db=mock_db
            )
        
        # Assertions
        assert result.category == "coffee_shop"
        assert len(result.locations) == 2
        assert result.best_location.name in ["Location A", "Location B"]
        assert result.summary is not None
        
        # Check that each location has required fields
        for loc_comparison in result.locations:
            assert loc_comparison.score >= 0
            assert loc_comparison.score <= 100
            assert len(loc_comparison.factors) > 0
            assert len(loc_comparison.pros) > 0
            assert len(loc_comparison.cons) > 0
            assert loc_comparison.confidence > 0
    
    def test_compare_locations_insufficient_locations(self):
        """Test comparison with insufficient locations."""
        locations = [LocationInput(lat=-7.282, lon=112.797, name="Only One")]
        mock_db = Mock()
        
        with pytest.raises(ValidationError):
            OptimizationService.compare_locations(
                locations=locations,
                category="coffee_shop",
                db=mock_db
            )
    
    def test_compare_locations_too_many_locations(self):
        """Test comparison with too many locations."""
        locations = [
            LocationInput(lat=-7.282, lon=112.797, name="Location 1"),
            LocationInput(lat=-7.285, lon=112.800, name="Location 2"),
            LocationInput(lat=-7.288, lon=112.803, name="Location 3"),
            LocationInput(lat=-7.291, lon=112.806, name="Location 4")
        ]
        mock_db = Mock()
        
        with pytest.raises(ValidationError):
            OptimizationService.compare_locations(
                locations=locations,
                category="coffee_shop",
                db=mock_db
            )
    
    def test_optimize_multi_branch_success(self):
        """Test successful multi-branch optimization."""
        # Setup mock data
        mock_hex_scores = []
        
        for i in range(5):
            hex_score = Mock()
            hex_score.h3_id = f"test_hex_{i}"
            hex_score.score = 80.0 - i * 5  # Decreasing scores
            hex_score.confidence = 0.8
            
            hex_feature = Mock()
            hex_feature.h3_id = f"test_hex_{i}"
            hex_feature.city = "surabaya"
            
            mock_hex_scores.append((hex_score, hex_feature))
        
        # Mock database session
        mock_db = Mock()
        mock_db.query.return_value.join.return_value.filter.return_value.order_by.return_value.all.return_value = mock_hex_scores
        
        request = MultiBranchRequest(
            category="coffee_shop",
            branch_count=3,
            city="surabaya",
            min_distance_km=1.5,
            min_score_threshold=60.0
        )
        
        # Mock h3.h3_to_geo to return different coordinates for each hex
        with patch('h3.h3_to_geo') as mock_h3_to_geo:
            mock_h3_to_geo.side_effect = [
                (-7.282, 112.797),  # First branch
                (-7.290, 112.805),  # Second branch (far enough)
                (-7.275, 112.789),  # Third branch (far enough)
            ]
            
            result = OptimizationService.optimize_multi_branch(
                request=request,
                db=mock_db
            )
        
        # Assertions
        assert result.category == "coffee_shop"
        assert result.requested_branches == 3
        assert len(result.recommended_branches) <= 3
        assert result.total_coverage_score > 0
        assert result.optimization_summary is not None
        
        # Check branch numbering and distances
        for i, branch in enumerate(result.recommended_branches):
            assert branch.branch_number == i + 1
            assert branch.score >= request.min_score_threshold
            if i > 0:  # Not the first branch
                assert branch.distance_to_nearest is not None
    
    def test_optimize_multi_branch_no_suitable_locations(self):
        """Test multi-branch optimization with no suitable locations."""
        # Mock empty database result
        mock_db = Mock()
        mock_db.query.return_value.join.return_value.filter.return_value.order_by.return_value.all.return_value = []
        
        request = MultiBranchRequest(
            category="coffee_shop",
            branch_count=3,
            city="nonexistent_city",
            min_distance_km=1.5,
            min_score_threshold=90.0  # Very high threshold
        )
        
        with pytest.raises(DataUnavailableError):
            OptimizationService.optimize_multi_branch(
                request=request,
                db=mock_db
            )
    
    def test_recommend_business_categories_success(self):
        """Test successful business category recommendations."""
        mock_db = Mock()
        
        request = BusinessRecommendationRequest(
            budget=75_000_000,
            city="surabaya"
        )
        
        result = OptimizationService.recommend_business_categories(
            request=request,
            db=mock_db
        )
        
        # Assertions
        assert result.budget == 75_000_000
        assert result.budget_category == "medium"
        assert result.city == "surabaya"
        assert not result.location_specific
        assert len(result.recommendations) > 0
        assert result.general_advice is not None
        
        # Check recommendation structure
        for rec in result.recommendations:
            assert rec.category in OptimizationService.BUSINESS_ESTIMATES
            assert rec.suitability_score >= 0
            assert rec.suitability_score <= 100
            assert rec.estimated_startup_cost > 0
            assert rec.estimated_monthly_revenue > 0
            assert rec.roi_months > 0
            assert len(rec.success_factors) > 0
            assert len(rec.risks) > 0
    
    def test_recommend_business_categories_with_location(self):
        """Test business recommendations with specific location."""
        # Mock hex feature for location-specific analysis
        hex_feature = Mock()
        hex_feature.h3_id = "test_hex_location"
        hex_feature.city = "surabaya"
        hex_feature.pop_density = 15000
        hex_feature.income_proxy = 7000000
        hex_feature.competitor_count = 1
        hex_feature.accessibility_score = 9.0
        hex_feature.risk_score = 2.0
        
        mock_db = Mock()
        mock_db.query.return_value.filter.return_value.first.return_value = hex_feature
        
        request = BusinessRecommendationRequest(
            budget=100_000_000,
            city="surabaya",
            lat=-7.282,
            lon=112.797
        )
        
        with patch('h3.geo_to_h3') as mock_h3:
            mock_h3.return_value = "test_hex_location"
            
            result = OptimizationService.recommend_business_categories(
                request=request,
                db=mock_db
            )
        
        # Assertions
        assert result.location_specific is True
        assert len(result.recommendations) > 0
        
        # Location-specific recommendations should have higher suitability scores
        # due to good location factors
        high_score_recs = [r for r in result.recommendations if r.suitability_score > 70]
        assert len(high_score_recs) > 0
    
    def test_calculate_distance(self):
        """Test distance calculation between two points."""
        # Test distance between two known points
        lat1, lon1 = -7.282, 112.797  # Surabaya center
        lat2, lon2 = -7.290, 112.805  # ~1.2km away
        
        distance = OptimizationService._calculate_distance(lat1, lon1, lat2, lon2)
        
        # Should be approximately 1.2km (allowing some tolerance)
        assert 1.0 <= distance <= 1.5
    
    def test_categorize_budget(self):
        """Test budget categorization."""
        assert OptimizationService._categorize_budget(30_000_000) == "low"
        assert OptimizationService._categorize_budget(75_000_000) == "medium"
        assert OptimizationService._categorize_budget(250_000_000) == "high"
    
    def test_calculate_business_suitability(self):
        """Test business suitability calculation."""
        # Test with sufficient budget and good location
        suitability = OptimizationService._calculate_business_suitability(
            category="coffee_shop",
            budget=60_000_000,
            location_score=80.0
        )
        
        assert 0 <= suitability <= 100
        assert suitability > 50  # Should be reasonably suitable
        
        # Test with insufficient budget
        low_suitability = OptimizationService._calculate_business_suitability(
            category="coffee_shop",
            budget=20_000_000,  # Below minimum for coffee shop
            location_score=80.0
        )
        
        assert low_suitability < suitability  # Should be lower
    
    def test_estimate_startup_cost(self):
        """Test startup cost estimation."""
        # Test with medium budget
        cost = OptimizationService._estimate_startup_cost("coffee_shop", 60_000_000)
        
        estimates = OptimizationService.BUSINESS_ESTIMATES["coffee_shop"]
        min_cost, max_cost = estimates["startup_cost_range"]
        
        assert min_cost <= cost <= max_cost
        
        # Cost should be reasonable percentage of budget
        assert cost <= 60_000_000 * 0.8  # Max 80% of budget
    
    def test_estimate_monthly_revenue(self):
        """Test monthly revenue estimation."""
        # Test with good location score
        revenue = OptimizationService._estimate_monthly_revenue(
            category="coffee_shop",
            budget=60_000_000,
            location_score=85.0
        )
        
        estimates = OptimizationService.BUSINESS_ESTIMATES["coffee_shop"]
        min_revenue, max_revenue = estimates["monthly_revenue_range"]
        
        # Revenue should be within reasonable range
        assert revenue > 0
        # Good location should boost revenue above minimum
        assert revenue > min_revenue
    
    def test_generate_pros_cons(self):
        """Test pros and cons generation."""
        from app.services.scoring import ScoringEngine
        
        # Create mock factors
        factors = [
            Mock(impact="positive", score=80, description="High population density"),
            Mock(impact="negative", score=30, description="High competition"),
            Mock(impact="neutral", score=60, description="Average accessibility")
        ]
        
        hex_features = Mock()
        
        pros, cons = OptimizationService._generate_pros_cons(factors, hex_features)
        
        assert len(pros) > 0
        assert len(cons) > 0
        assert "High population density" in pros
        assert "High competition" in cons
    
    def test_generate_location_recommendation(self):
        """Test location-specific recommendation generation."""
        factors = []  # Empty for simplicity
        
        # Test high score recommendation
        high_rec = OptimizationService._generate_location_recommendation(
            score=85, factors=factors, category="coffee_shop", location_name="Great Location"
        )
        assert "sangat direkomendasikan" in high_rec.lower()
        assert "Great Location" in high_rec
        
        # Test low score recommendation
        low_rec = OptimizationService._generate_location_recommendation(
            score=25, factors=factors, category="coffee_shop", location_name="Poor Location"
        )
        assert "kurang ideal" in low_rec.lower()
        assert "Poor Location" in low_rec
    
    def test_generate_comparison_summary(self):
        """Test comparison summary generation."""
        # Create mock comparisons with different scores
        comparisons = [
            Mock(score=85, location=Mock(name="Location A")),
            Mock(score=60, location=Mock(name="Location B")),
            Mock(score=45, location=Mock(name="Location C"))
        ]
        
        summary = OptimizationService._generate_comparison_summary(comparisons, "coffee_shop")
        
        assert isinstance(summary, str)
        assert len(summary) > 0
        # Should mention the best location
        assert "Location A" in summary or "perbedaan" in summary.lower()
    
    def test_generate_optimization_summary(self):
        """Test optimization summary generation."""
        # Test successful optimization
        success_summary = OptimizationService._generate_optimization_summary(
            requested=3, achieved=3, avg_score=75.5
        )
        assert "berhasil" in success_summary.lower()
        assert "3" in success_summary
        
        # Test partial optimization
        partial_summary = OptimizationService._generate_optimization_summary(
            requested=5, achieved=3, avg_score=68.2
        )
        assert "3 dari 5" in partial_summary
        
        # Test failed optimization
        failed_summary = OptimizationService._generate_optimization_summary(
            requested=3, achieved=0, avg_score=0
        )
        assert "tidak dapat" in failed_summary.lower()
    
    def test_generate_budget_advice(self):
        """Test budget advice generation."""
        # Test low budget advice
        low_advice = OptimizationService._generate_budget_advice(30_000_000, "low")
        assert "budget terbatas" in low_advice.lower()
        
        # Test medium budget advice
        medium_advice = OptimizationService._generate_budget_advice(75_000_000, "medium")
        assert "cukup" in medium_advice.lower()
        
        # Test high budget advice
        high_advice = OptimizationService._generate_budget_advice(300_000_000, "high")
        assert "budget besar" in high_advice.lower()