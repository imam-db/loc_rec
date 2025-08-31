"""
Integration tests for optimization API endpoints.
"""

import pytest
import json
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from unittest.mock import patch

from app.main import app
from app.models.geo import GeoHexFeature, HexScore
from app.models.user import User, SubscriptionTier


class TestOptimizationEndpoints:
    """Integration tests for optimization endpoints."""
    
    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)
    
    @pytest.fixture
    def test_user(self, db_session: Session):
        """Create test user."""
        user = User(
            email="test@example.com",
            password_hash="hashed_password",
            subscription_tier=SubscriptionTier.PRO,
            api_quota_used=0
        )
        db_session.add(user)
        db_session.commit()
        return user
    
    @pytest.fixture
    def auth_headers(self, test_user):
        """Create authentication headers."""
        # Mock JWT token for testing
        return {"Authorization": "Bearer test_token"}
    
    @pytest.fixture
    def sample_hex_data(self, db_session: Session):
        """Create sample hex data for testing."""
        hex_features = []
        hex_scores = []
        
        # Create multiple hex features with varying scores
        for i in range(5):
            h3_id = f"test_hex_{i}"
            
            hex_feature = GeoHexFeature(
                h3_id=h3_id,
                city="surabaya",
                pop_density=8000 + i * 2000,
                income_proxy=4000000 + i * 1000000,
                competitor_count=i,
                accessibility_score=6.0 + i * 0.8,
                risk_score=3.0 - i * 0.3
            )
            hex_features.append(hex_feature)
            
            hex_score = HexScore(
                h3_id=h3_id,
                category="coffee_shop",
                score=60.0 + i * 8,  # Scores from 60 to 92
                confidence=0.75 + i * 0.05,
                factors={"factors": [], "recommendation": f"Test recommendation {i}"}
            )
            hex_scores.append(hex_score)
        
        db_session.add_all(hex_features + hex_scores)
        db_session.commit()
        
        return hex_features, hex_scores
    
    def test_compare_locations_success(self, client, sample_hex_data, auth_headers):
        """Test successful location comparison."""
        locations_data = [
            {"lat": -7.282, "lon": 112.797, "name": "Location A"},
            {"lat": -7.285, "lon": 112.800, "name": "Location B"}
        ]
        
        with patch('h3.geo_to_h3') as mock_h3:
            mock_h3.side_effect = ["test_hex_0", "test_hex_1"]
            
            with patch('app.api.deps.get_current_user_optional') as mock_user:
                mock_user.return_value = None  # Anonymous user
                
                response = client.get(
                    "/api/v1/locations/compare",
                    params={
                        "locations": json.dumps(locations_data),
                        "category": "coffee_shop"
                    }
                )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["category"] == "coffee_shop"
        assert len(data["locations"]) == 2
        assert "best_location" in data
        assert "summary" in data
        assert "generated_at" in data
        
        # Check location comparison structure
        for location in data["locations"]:
            assert "location" in location
            assert "score" in location
            assert "h3_id" in location
            assert "factors" in location
            assert "pros" in location
            assert "cons" in location
            assert "recommendation" in location
            assert "confidence" in location
            
            assert 0 <= location["score"] <= 100
            assert 0 <= location["confidence"] <= 1
    
    def test_compare_locations_invalid_json(self, client):
        """Test location comparison with invalid JSON."""
        with patch('app.api.deps.get_current_user_optional') as mock_user:
            mock_user.return_value = None
            
            response = client.get(
                "/api/v1/locations/compare",
                params={
                    "locations": "invalid json",
                    "category": "coffee_shop"
                }
            )
        
        assert response.status_code == 422
        assert "Invalid locations format" in response.json()["detail"]
    
    def test_compare_locations_insufficient_locations(self, client):
        """Test comparison with only one location."""
        locations_data = [{"lat": -7.282, "lon": 112.797, "name": "Only One"}]
        
        with patch('app.api.deps.get_current_user_optional') as mock_user:
            mock_user.return_value = None
            
            response = client.get(
                "/api/v1/locations/compare",
                params={
                    "locations": json.dumps(locations_data),
                    "category": "coffee_shop"
                }
            )
        
        assert response.status_code == 400
        assert "At least 2 locations required" in response.json()["detail"]
    
    def test_multi_branch_optimization_success(self, client, sample_hex_data):
        """Test successful multi-branch optimization."""
        request_data = {
            "category": "coffee_shop",
            "branch_count": 3,
            "city": "surabaya",
            "min_distance_km": 1.5,
            "min_score_threshold": 60.0
        }
        
        # Mock h3.h3_to_geo to return different coordinates
        with patch('h3.h3_to_geo') as mock_h3_to_geo:
            mock_h3_to_geo.side_effect = [
                (-7.282, 112.797),
                (-7.290, 112.805),
                (-7.275, 112.789)
            ]
            
            with patch('app.api.deps.get_current_user_optional') as mock_user:
                mock_user.return_value = None
                
                response = client.post(
                    "/api/v1/locations/multi-branch",
                    json=request_data
                )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["category"] == "coffee_shop"
        assert data["requested_branches"] == 3
        assert "recommended_branches" in data
        assert "total_coverage_score" in data
        assert "optimization_summary" in data
        assert "constraints_applied" in data
        assert "generated_at" in data
        
        # Check branch structure
        for branch in data["recommended_branches"]:
            assert "branch_number" in branch
            assert "lat" in branch
            assert "lon" in branch
            assert "h3_id" in branch
            assert "score" in branch
            assert "confidence" in branch
            assert "area_name" in branch
            assert "reasoning" in branch
            
            assert branch["score"] >= request_data["min_score_threshold"]
            assert 0 <= branch["confidence"] <= 1
    
    def test_multi_branch_optimization_no_data(self, client):
        """Test multi-branch optimization with no available data."""
        request_data = {
            "category": "coffee_shop",
            "branch_count": 3,
            "city": "nonexistent_city",
            "min_distance_km": 1.5,
            "min_score_threshold": 50.0
        }
        
        with patch('app.api.deps.get_current_user_optional') as mock_user:
            mock_user.return_value = None
            
            response = client.post(
                "/api/v1/locations/multi-branch",
                json=request_data
            )
        
        assert response.status_code == 404
        assert "No suitable locations found" in response.json()["detail"]
    
    def test_multi_branch_optimization_invalid_request(self, client):
        """Test multi-branch optimization with invalid request."""
        request_data = {
            "category": "coffee_shop",
            "branch_count": 25,  # Exceeds maximum
            "city": "surabaya"
        }
        
        response = client.post(
            "/api/v1/locations/multi-branch",
            json=request_data
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_business_recommendations_success(self, client, sample_hex_data):
        """Test successful business recommendations."""
        request_data = {
            "budget": 75_000_000,
            "city": "surabaya"
        }
        
        with patch('app.api.deps.get_current_user_optional') as mock_user:
            mock_user.return_value = None
            
            response = client.post(
                "/api/v1/locations/suggest",
                json=request_data
            )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["budget"] == 75_000_000
        assert data["budget_category"] == "medium"
        assert data["city"] == "surabaya"
        assert data["location_specific"] is False
        assert "recommendations" in data
        assert "general_advice" in data
        assert "generated_at" in data
        
        # Check recommendations structure
        assert len(data["recommendations"]) > 0
        for rec in data["recommendations"]:
            assert "category" in rec
            assert "category_name" in rec
            assert "suitability_score" in rec
            assert "estimated_startup_cost" in rec
            assert "estimated_monthly_revenue" in rec
            assert "roi_months" in rec
            assert "market_demand" in rec
            assert "success_factors" in rec
            assert "risks" in rec
            assert "location_requirements" in rec
            
            assert 0 <= rec["suitability_score"] <= 100
            assert rec["estimated_startup_cost"] > 0
            assert rec["estimated_monthly_revenue"] > 0
            assert rec["roi_months"] > 0
    
    def test_business_recommendations_with_location(self, client, sample_hex_data):
        """Test business recommendations with specific location."""
        request_data = {
            "budget": 100_000_000,
            "city": "surabaya",
            "lat": -7.282,
            "lon": 112.797
        }
        
        with patch('h3.geo_to_h3') as mock_h3:
            mock_h3.return_value = "test_hex_0"
            
            with patch('app.api.deps.get_current_user_optional') as mock_user:
                mock_user.return_value = None
                
                response = client.post(
                    "/api/v1/locations/suggest",
                    json=request_data
                )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["location_specific"] is True
        assert len(data["recommendations"]) > 0
    
    def test_business_recommendations_invalid_budget(self, client):
        """Test business recommendations with invalid budget."""
        request_data = {
            "budget": 5_000_000,  # Below minimum
            "city": "surabaya"
        }
        
        response = client.post(
            "/api/v1/locations/suggest",
            json=request_data
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_quota_enforcement_comparison(self, client, test_user, sample_hex_data):
        """Test quota enforcement for comparison endpoint."""
        # Set user quota to maximum
        test_user.api_quota_used = test_user.quota_limit
        
        locations_data = [
            {"lat": -7.282, "lon": 112.797, "name": "Location A"},
            {"lat": -7.285, "lon": 112.800, "name": "Location B"}
        ]
        
        with patch('app.api.deps.get_current_user_optional') as mock_user:
            mock_user.return_value = test_user
            
            response = client.get(
                "/api/v1/locations/compare",
                params={
                    "locations": json.dumps(locations_data),
                    "category": "coffee_shop"
                }
            )
        
        assert response.status_code == 429
        assert "API quota exceeded" in response.json()["detail"]["error"]
    
    def test_quota_enforcement_multi_branch(self, client, test_user, sample_hex_data):
        """Test quota enforcement for multi-branch endpoint."""
        # Set user quota near maximum (multi-branch uses 2x quota)
        test_user.api_quota_used = test_user.quota_limit - 1
        
        request_data = {
            "category": "coffee_shop",
            "branch_count": 3,
            "city": "surabaya"
        }
        
        with patch('app.api.deps.get_current_user_optional') as mock_user:
            mock_user.return_value = test_user
            
            response = client.post(
                "/api/v1/locations/multi-branch",
                json=request_data
            )
        
        assert response.status_code == 429
        assert "API quota exceeded" in response.json()["detail"]["error"]
    
    def test_anonymous_user_access(self, client, sample_hex_data):
        """Test that anonymous users can access endpoints with limitations."""
        # Test comparison endpoint
        locations_data = [
            {"lat": -7.282, "lon": 112.797, "name": "Location A"},
            {"lat": -7.285, "lon": 112.800, "name": "Location B"}
        ]
        
        with patch('h3.geo_to_h3') as mock_h3:
            mock_h3.side_effect = ["test_hex_0", "test_hex_1"]
            
            with patch('app.api.deps.get_current_user_optional') as mock_user:
                mock_user.return_value = None
                
                response = client.get(
                    "/api/v1/locations/compare",
                    params={
                        "locations": json.dumps(locations_data),
                        "category": "coffee_shop"
                    }
                )
        
        assert response.status_code == 200
        
        # Test business recommendations
        request_data = {
            "budget": 75_000_000,
            "city": "surabaya"
        }
        
        with patch('app.api.deps.get_current_user_optional') as mock_user:
            mock_user.return_value = None
            
            response = client.post(
                "/api/v1/locations/suggest",
                json=request_data
            )
        
        assert response.status_code == 200
    
    def test_error_handling_database_error(self, client):
        """Test error handling when database is unavailable."""
        locations_data = [
            {"lat": -7.282, "lon": 112.797, "name": "Location A"},
            {"lat": -7.285, "lon": 112.800, "name": "Location B"}
        ]
        
        with patch('app.api.deps.get_db') as mock_db:
            mock_db.side_effect = Exception("Database connection failed")
            
            with patch('app.api.deps.get_current_user_optional') as mock_user:
                mock_user.return_value = None
                
                response = client.get(
                    "/api/v1/locations/compare",
                    params={
                        "locations": json.dumps(locations_data),
                        "category": "coffee_shop"
                    }
                )
        
        assert response.status_code == 500
    
    def test_category_validation(self, client):
        """Test business category validation."""
        locations_data = [
            {"lat": -7.282, "lon": 112.797, "name": "Location A"},
            {"lat": -7.285, "lon": 112.800, "name": "Location B"}
        ]
        
        with patch('app.api.deps.get_current_user_optional') as mock_user:
            mock_user.return_value = None
            
            response = client.get(
                "/api/v1/locations/compare",
                params={
                    "locations": json.dumps(locations_data),
                    "category": "invalid_category"
                }
            )
        
        assert response.status_code == 422  # Validation error
    
    def test_coordinate_validation(self, client):
        """Test coordinate validation in location inputs."""
        locations_data = [
            {"lat": 200, "lon": 300, "name": "Invalid Location"},  # Invalid coordinates
            {"lat": -7.285, "lon": 112.800, "name": "Valid Location"}
        ]
        
        with patch('app.api.deps.get_current_user_optional') as mock_user:
            mock_user.return_value = None
            
            response = client.get(
                "/api/v1/locations/compare",
                params={
                    "locations": json.dumps(locations_data),
                    "category": "coffee_shop"
                }
            )
        
        assert response.status_code == 422  # Validation error