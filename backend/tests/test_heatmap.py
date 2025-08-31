"""
Tests for heatmap functionality including data processing, caching, and API endpoints.
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime
from sqlalchemy.orm import Session

from app.services.heatmap import HeatmapService
from app.services.cache import CacheService
from app.models.geo import GeoHexFeature, HexScore
from app.services.scoring import BusinessCategory


class TestHeatmapService:
    """Test cases for HeatmapService."""
    
    def test_get_heatmap_data_success(self, db_session: Session, sample_hex_features, sample_hex_scores):
        """Test successful retrieval of heatmap data."""
        # Add test data to database
        for feature in sample_hex_features:
            db_session.add(feature)
        for score in sample_hex_scores:
            db_session.add(score)
        db_session.commit()
        
        # Get heatmap data
        result = HeatmapService.get_heatmap_data(
            db=db_session,
            city="surabaya",
            category="coffee_shop",
            limit=10
        )
        
        assert len(result) > 0
        assert all("h3_id" in item for item in result)
        assert all("score" in item for item in result)
        assert all("geometry" in item for item in result)
    
    def test_get_heatmap_data_with_min_score_filter(self, db_session: Session, sample_hex_features, sample_hex_scores):
        """Test heatmap data retrieval with minimum score filter."""
        # Add test data
        for feature in sample_hex_features:
            db_session.add(feature)
        for score in sample_hex_scores:
            db_session.add(score)
        db_session.commit()
        
        # Get data with min score filter
        result = HeatmapService.get_heatmap_data(
            db=db_session,
            city="surabaya",
            category="coffee_shop",
            min_score=70.0
        )
        
        # All results should have score >= 70
        assert all(item["score"] >= 70.0 for item in result)
    
    def test_get_top_areas_success(self, db_session: Session, sample_hex_features, sample_hex_scores):
        """Test successful retrieval of top areas."""
        # Add test data
        for feature in sample_hex_features:
            db_session.add(feature)
        for score in sample_hex_scores:
            db_session.add(score)
        db_session.commit()
        
        # Get top areas
        result = HeatmapService.get_top_areas(
            db=db_session,
            city="surabaya",
            category="coffee_shop",
            limit=3
        )
        
        assert len(result) <= 3
        assert all("rank" in item for item in result)
        assert all("score" in item for item in result)
        assert all("description" in item for item in result)
        
        # Check ranking order (should be descending by score)
        if len(result) > 1:
            for i in range(len(result) - 1):
                assert result[i]["score"] >= result[i + 1]["score"]
    
    def test_get_heatmap_statistics(self, db_session: Session, sample_hex_features, sample_hex_scores):
        """Test heatmap statistics calculation."""
        # Add test data
        for feature in sample_hex_features:
            db_session.add(feature)
        for score in sample_hex_scores:
            db_session.add(score)
        db_session.commit()
        
        # Get statistics
        stats = HeatmapService.get_heatmap_statistics(
            db=db_session,
            city="surabaya",
            category="coffee_shop"
        )
        
        assert "total_hexes" in stats
        assert "avg_score" in stats
        assert "min_score" in stats
        assert "max_score" in stats
        assert "score_distribution" in stats
        assert stats["total_hexes"] > 0
    
    def test_precompute_all_scores(self, db_session: Session, sample_hex_features):
        """Test score precomputation for all hexagons."""
        # Add hex features
        for feature in sample_hex_features:
            db_session.add(feature)
        db_session.commit()
        
        # Precompute scores
        stats = HeatmapService.precompute_all_scores(
            db=db_session,
            city="surabaya",
            force_refresh=False
        )
        
        assert "processed" in stats
        assert "created" in stats
        assert "updated" in stats
        assert "errors" in stats
        assert stats["processed"] > 0
        
        # Verify scores were created
        score_count = db_session.query(HexScore).count()
        assert score_count > 0


class TestCacheService:
    """Test cases for CacheService."""
    
    def test_cache_service_initialization(self):
        """Test cache service initialization."""
        cache_service = CacheService()
        # Should not raise an exception
        assert cache_service is not None
    
    @patch('redis.from_url')
    def test_set_and_get_heatmap_data(self, mock_redis):
        """Test caching and retrieval of heatmap data."""
        # Mock Redis client
        mock_client = Mock()
        mock_redis.return_value = mock_client
        mock_client.ping.return_value = True
        
        cache_service = CacheService()
        
        # Test data
        test_data = {
            "hex_scores": [
                {"h3_id": "test_hex", "score": 85.5, "confidence": 0.87}
            ]
        }
        
        # Mock setex to return True
        mock_client.setex.return_value = True
        
        # Set cache
        result = cache_service.set_heatmap_data("surabaya", "coffee_shop", test_data)
        assert result is True
        
        # Mock get to return pickled data
        import pickle
        mock_client.get.return_value = pickle.dumps(test_data)
        
        # Get cache
        cached_data = cache_service.get_heatmap_data("surabaya", "coffee_shop")
        assert cached_data == test_data
    
    @patch('redis.from_url')
    def test_cache_miss(self, mock_redis):
        """Test cache miss scenario."""
        mock_client = Mock()
        mock_redis.return_value = mock_client
        mock_client.ping.return_value = True
        mock_client.get.return_value = None
        
        cache_service = CacheService()
        
        # Should return None for cache miss
        result = cache_service.get_heatmap_data("surabaya", "coffee_shop")
        assert result is None
    
    @patch('redis.from_url')
    def test_cache_unavailable(self, mock_redis):
        """Test behavior when Redis is unavailable."""
        mock_redis.side_effect = Exception("Redis connection failed")
        
        cache_service = CacheService()
        
        # Should handle gracefully
        assert cache_service.is_available() is False
        assert cache_service.get_heatmap_data("surabaya", "coffee_shop") is None
        assert cache_service.set_heatmap_data("surabaya", "coffee_shop", {}) is False


class TestHeatmapAPI:
    """Test cases for heatmap API endpoints."""
    
    def test_heatmap_endpoint_success(self, client, db_session, sample_hex_features, sample_hex_scores):
        """Test successful heatmap API call."""
        # Add test data
        for feature in sample_hex_features:
            db_session.add(feature)
        for score in sample_hex_scores:
            db_session.add(score)
        db_session.commit()
        
        # Make API request
        response = client.get(
            "/api/v1/locations/heatmap",
            params={"city": "surabaya", "category": "coffee_shop"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "city" in data
        assert "category" in data
        assert "hex_scores" in data
        assert "top_areas" in data
        assert "metadata" in data
        
        assert data["city"] == "surabaya"
        assert data["category"] == "coffee_shop"
        assert len(data["hex_scores"]) > 0
        assert len(data["top_areas"]) > 0
    
    def test_heatmap_endpoint_with_filters(self, client, db_session, sample_hex_features, sample_hex_scores):
        """Test heatmap API with filters."""
        # Add test data
        for feature in sample_hex_features:
            db_session.add(feature)
        for score in sample_hex_scores:
            db_session.add(score)
        db_session.commit()
        
        # Make API request with filters
        response = client.get(
            "/api/v1/locations/heatmap",
            params={
                "city": "surabaya",
                "category": "coffee_shop",
                "min_score": 70,
                "limit": 5
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check filters applied
        assert len(data["hex_scores"]) <= 5
        assert all(hex_data["score"] >= 70 for hex_data in data["hex_scores"])
    
    def test_heatmap_endpoint_invalid_category(self, client):
        """Test heatmap API with invalid category."""
        response = client.get(
            "/api/v1/locations/heatmap",
            params={"city": "surabaya", "category": "invalid_category"}
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_heatmap_endpoint_no_data(self, client, db_session):
        """Test heatmap API when no data is available."""
        response = client.get(
            "/api/v1/locations/heatmap",
            params={"city": "nonexistent_city", "category": "coffee_shop"}
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "error" in data["detail"]


# Fixtures for testing
@pytest.fixture
def sample_hex_features():
    """Create sample hex features for testing."""
    features = []
    
    for i in range(5):
        feature = GeoHexFeature(
            h3_id=f"test_hex_{i}",
            city="surabaya",
            geom=f"POLYGON((0 0, 1 0, 1 1, 0 1, 0 0))",  # Simple polygon
            pop_density=10000 + i * 1000,
            income_proxy=5000000 + i * 500000,
            competitor_count=i,
            accessibility_score=7.0 + i * 0.5,
            risk_score=3.0 - i * 0.2
        )
        features.append(feature)
    
    return features


@pytest.fixture
def sample_hex_scores():
    """Create sample hex scores for testing."""
    scores = []
    
    for i in range(5):
        score = HexScore(
            h3_id=f"test_hex_{i}",
            category="coffee_shop",
            score=60.0 + i * 5.0,
            factors={
                "factors": [
                    {
                        "name": "Population Density",
                        "value": f"{10000 + i * 1000} people/km²",
                        "score": 70.0 + i * 2.0,
                        "description": "Test description",
                        "impact": "positive"
                    }
                ],
                "recommendation": "Test recommendation"
            },
            confidence=0.8 + i * 0.02
        )
        scores.append(score)
    
    return scores