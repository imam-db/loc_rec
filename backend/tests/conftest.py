import pytest
import os
import asyncio
import json
import tempfile
from datetime import datetime, timedelta
from typing import Generator, Dict, List, Any
from unittest.mock import AsyncMock, Mock, patch
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.main import app
from app.api.deps import get_db
from app.core.database import Base
from app.models.geo import GeoHexFeature, HexScore
from app.models.user import User
from app.services.auth import AuthService
from app.schemas.user import UserCreate

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def db() -> Generator[Session, None, None]:
    """Create a fresh database session for each test."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db: Session) -> Generator[TestClient, None, None]:
    """Create a test client with database dependency override."""
    
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def db_session():
    """Create a database session for testing."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def mock_redis():
    """Create a mock Redis client."""
    mock_redis = AsyncMock()
    
    # Mock common Redis operations
    mock_redis.get.return_value = None
    mock_redis.set.return_value = True
    mock_redis.setex.return_value = True
    mock_redis.delete.return_value = 1
    mock_redis.exists.return_value = False
    mock_redis.ping.return_value = True
    mock_redis.flushdb.return_value = True
    
    # Mock pipeline
    mock_pipeline = AsyncMock()
    mock_redis.pipeline.return_value = mock_pipeline
    mock_pipeline.execute.return_value = [True, True, True]
    
    return mock_redis


@pytest.fixture
def authenticated_client(client: TestClient, db: Session):
    """Create an authenticated client for testing protected endpoints."""
    from app.services.auth import AuthService
    from app.schemas.user import UserCreate
    
    # Create test user
    user_data = UserCreate(
        email="test@example.com",
        password="TestPassword123",
        full_name="Test User"
    )
    user = AuthService.create_user(db, user_data)
    
    # Login to get token
    login_response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "TestPassword123"
    })
    token = login_response.json()["access_token"]
    
    # Set authorization header
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client, user


@pytest.fixture
def sample_coordinates():
    """Provide sample coordinates for Surabaya."""
    return {
        'surabaya_center': {'lat': -7.2575, 'lon': 112.7521},
        'surabaya_north': {'lat': -7.2000, 'lon': 112.7500},
        'surabaya_south': {'lat': -7.3000, 'lon': 112.7500},
        'invalid_coords': {'lat': 91.0, 'lon': 181.0},
    }


@pytest.fixture
def comprehensive_test_data(db: Session):
    """Create comprehensive test data covering all major scenarios."""
    # Create diverse hex features for different test scenarios
    hex_features = []
    hex_scores = []
    
    # High-quality locations (should score 80-100)
    high_quality_locations = [
        {
            "h3_id": "8a1fb46622dffff",
            "city": "surabaya",
            "pop_density": 18000,
            "income_proxy": 9000000,
            "competitor_count": 1,
            "accessibility_score": 9.5,
            "risk_score": 1.0,
            "description": "Premium business district"
        },
        {
            "h3_id": "8a1fb46622dff00",
            "city": "surabaya", 
            "pop_density": 16000,
            "income_proxy": 8500000,
            "competitor_count": 2,
            "accessibility_score": 9.0,
            "risk_score": 1.5,
            "description": "High-end residential area"
        }
    ]
    
    # Medium-quality locations (should score 50-79)
    medium_quality_locations = [
        {
            "h3_id": "8a1fb46622dff11",
            "city": "surabaya",
            "pop_density": 10000,
            "income_proxy": 5500000,
            "competitor_count": 4,
            "accessibility_score": 6.5,
            "risk_score": 3.5,
            "description": "Middle-class neighborhood"
        },
        {
            "h3_id": "8a1fb46622dff22",
            "city": "surabaya",
            "pop_density": 8500,
            "income_proxy": 4800000,
            "competitor_count": 5,
            "accessibility_score": 6.0,
            "risk_score": 4.0,
            "description": "Suburban commercial area"
        }
    ]
    
    # Low-quality locations (should score 0-49)
    low_quality_locations = [
        {
            "h3_id": "8a1fb46622dff33",
            "city": "surabaya",
            "pop_density": 3000,
            "income_proxy": 2800000,
            "competitor_count": 12,
            "accessibility_score": 3.0,
            "risk_score": 7.5,
            "description": "Low-income area with high competition"
        },
        {
            "h3_id": "8a1fb46622dff44",
            "city": "surabaya",
            "pop_density": 1500,
            "income_proxy": 2200000,
            "competitor_count": 15,
            "accessibility_score": 2.5,
            "risk_score": 8.0,
            "description": "Remote area with poor accessibility"
        }
    ]
    
    # Edge case locations (extreme values)
    edge_case_locations = [
        {
            "h3_id": "8a1fb46622dff55",
            "city": "surabaya",
            "pop_density": 0,  # No population
            "income_proxy": 0,
            "competitor_count": 0,
            "accessibility_score": 0.0,
            "risk_score": 0.0,
            "description": "Empty area"
        },
        {
            "h3_id": "8a1fb46622dff66",
            "city": "surabaya",
            "pop_density": 25000,  # Very high density
            "income_proxy": 15000000,  # Very high income
            "competitor_count": 0,
            "accessibility_score": 10.0,
            "risk_score": 0.0,
            "description": "Ideal location (theoretical maximum)"
        }
    ]
    
    all_locations = (high_quality_locations + medium_quality_locations + 
                    low_quality_locations + edge_case_locations)
    
    # Create hex features
    for location_data in all_locations:
        hex_feature = GeoHexFeature(
            h3_id=location_data["h3_id"],
            city=location_data["city"],
            pop_density=location_data["pop_density"],
            income_proxy=location_data["income_proxy"],
            competitor_count=location_data["competitor_count"],
            accessibility_score=location_data["accessibility_score"],
            risk_score=location_data["risk_score"],
            updated_at=datetime.utcnow()
        )
        hex_features.append(hex_feature)
        db.add(hex_feature)
        
        # Create hex scores for all business categories
        categories = ["coffee_shop", "restaurant", "laundry", "barbershop", "fried_chicken"]
        for category in categories:
            # Calculate expected score based on location quality
            if location_data in high_quality_locations:
                base_score = 85
            elif location_data in medium_quality_locations:
                base_score = 65
            elif location_data in low_quality_locations:
                base_score = 25
            else:  # edge cases
                base_score = 50
            
            # Add some category-specific variation
            category_multipliers = {
                "coffee_shop": 1.0,
                "restaurant": 0.95,
                "laundry": 1.05,
                "barbershop": 0.9,
                "fried_chicken": 1.1
            }
            
            final_score = min(100, max(0, base_score * category_multipliers[category]))
            
            hex_score = HexScore(
                h3_id=location_data["h3_id"],
                category=category,
                score=final_score,
                factors={
                    "population": {"score": 75, "impact": "positive"},
                    "income": {"score": 80, "impact": "positive"},
                    "competition": {"score": 60, "impact": "negative"},
                    "accessibility": {"score": 85, "impact": "positive"},
                    "risk": {"score": 70, "impact": "positive"}
                },
                confidence=0.85,
                created_at=datetime.utcnow()
            )
            hex_scores.append(hex_score)
            db.add(hex_score)
    
    db.commit()
    
    return {
        "hex_features": hex_features,
        "hex_scores": hex_scores,
        "high_quality": high_quality_locations,
        "medium_quality": medium_quality_locations,
        "low_quality": low_quality_locations,
        "edge_cases": edge_case_locations
    }


@pytest.fixture
def performance_test_data(db: Session):
    """Create large dataset for performance testing."""
    hex_features = []
    hex_scores = []
    
    # Create 1000 hex features for performance testing
    for i in range(1000):
        h3_id = f"8a1fb46622d{i:04x}"  # Use hex format for variety
        
        # Generate realistic but varied data
        hex_feature = GeoHexFeature(
            h3_id=h3_id,
            city="surabaya",
            pop_density=2000 + (i * 15) % 18000,  # 2K to 20K
            income_proxy=2500000 + (i * 50000) % 10000000,  # 2.5M to 12.5M
            competitor_count=i % 20,  # 0 to 19
            accessibility_score=float((i % 100) / 10),  # 0.0 to 9.9
            risk_score=float((i % 100) / 10),  # 0.0 to 9.9
            updated_at=datetime.utcnow() - timedelta(days=i % 30)
        )
        hex_features.append(hex_feature)
        db.add(hex_feature)
        
        # Create scores for 2-3 random categories per hex
        categories = ["coffee_shop", "restaurant", "laundry", "barbershop", "fried_chicken"]
        selected_categories = categories[:(i % 3) + 2]  # 2-4 categories per hex
        
        for category in selected_categories:
            score = 20 + (i * 7) % 60  # Scores between 20-80
            hex_score = HexScore(
                h3_id=h3_id,
                category=category,
                score=float(score),
                factors={"test": f"data_{i}"},
                confidence=0.5 + (i % 50) / 100,  # 0.5 to 1.0
                created_at=datetime.utcnow() - timedelta(hours=i % 24)
            )
            hex_scores.append(hex_score)
            db.add(hex_score)
    
    db.commit()
    return hex_features, hex_scores


@pytest.fixture
def test_users(db: Session):
    """Create test users with different subscription tiers."""
    users = []
    
    user_configs = [
        {
            "email": "free_user@example.com",
            "password": "FreeUser123",
            "full_name": "Free User",
            "subscription_tier": "free"
        },
        {
            "email": "pro_user@example.com", 
            "password": "ProUser123",
            "full_name": "Pro User",
            "subscription_tier": "pro"
        },
        {
            "email": "business_user@example.com",
            "password": "BusinessUser123", 
            "full_name": "Business User",
            "subscription_tier": "business"
        },
        {
            "email": "enterprise_user@example.com",
            "password": "EnterpriseUser123",
            "full_name": "Enterprise User", 
            "subscription_tier": "enterprise"
        }
    ]
    
    for config in user_configs:
        user_create = UserCreate(
            email=config["email"],
            password=config["password"],
            full_name=config["full_name"]
        )
        user = AuthService.create_user(db, user_create)
        user.subscription_tier = config["subscription_tier"]
        users.append(user)
    
    db.commit()
    return users


@pytest.fixture
def mock_external_services():
    """Mock external services for testing."""
    mocks = {}
    
    # Mock Redis
    mock_redis = AsyncMock()
    mock_redis.get.return_value = None
    mock_redis.setex.return_value = True
    mock_redis.delete.return_value = 1
    mock_redis.exists.return_value = False
    mock_redis.ping.return_value = True
    mock_redis.flushdb.return_value = True
    
    # Mock pipeline
    mock_pipeline = AsyncMock()
    mock_redis.pipeline.return_value = mock_pipeline
    mock_pipeline.execute.return_value = [True, True, True]
    
    mocks['redis'] = mock_redis
    
    # Mock external APIs (if any)
    mock_external_api = Mock()
    mock_external_api.get_demographic_data.return_value = {
        "population": 15000,
        "income_median": 6000000,
        "age_distribution": {"18-35": 0.4, "36-50": 0.35, "50+": 0.25}
    }
    mocks['external_api'] = mock_external_api
    
    return mocks


@pytest.fixture
def temp_file_storage():
    """Create temporary file storage for testing file operations."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    
    # Cleanup
    import shutil
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def mock_background_jobs():
    """Mock background job system for testing."""
    mock_scheduler = Mock()
    mock_scheduler.add_job.return_value = Mock(id="test_job_id")
    mock_scheduler.remove_job.return_value = True
    mock_scheduler.get_jobs.return_value = []
    
    return mock_scheduler


@pytest.fixture
def api_test_scenarios():
    """Provide test scenarios for API endpoint testing."""
    return {
        "valid_coordinates": [
            {"lat": -7.2575, "lon": 112.7521, "description": "Surabaya center"},
            {"lat": -7.2600, "lon": 112.7550, "description": "Surabaya north"},
            {"lat": -7.2550, "lon": 112.7500, "description": "Surabaya south"},
        ],
        "invalid_coordinates": [
            {"lat": 91.0, "lon": 112.7521, "description": "Invalid latitude"},
            {"lat": -7.2575, "lon": 181.0, "description": "Invalid longitude"},
            {"lat": -91.0, "lon": -181.0, "description": "Both invalid"},
        ],
        "edge_coordinates": [
            {"lat": 90.0, "lon": 180.0, "description": "Maximum valid"},
            {"lat": -90.0, "lon": -180.0, "description": "Minimum valid"},
            {"lat": 0.0, "lon": 0.0, "description": "Zero coordinates"},
        ],
        "business_categories": [
            "coffee_shop", "restaurant", "laundry", "barbershop", "fried_chicken"
        ],
        "invalid_categories": [
            "invalid_category", "nonexistent", "", "123", "special@chars"
        ]
    }


@pytest.fixture
def database_test_scenarios():
    """Provide test scenarios for database testing."""
    return {
        "valid_hex_features": [
            {
                "h3_id": "8a1fb46622dffff",
                "city": "surabaya",
                "pop_density": 12000,
                "income_proxy": 6500000,
                "competitor_count": 3,
                "accessibility_score": 7.5,
                "risk_score": 2.5
            }
        ],
        "invalid_hex_features": [
            {
                "h3_id": "",  # Empty H3 ID
                "city": "surabaya",
                "pop_density": 12000,
                "income_proxy": 6500000,
                "competitor_count": 3,
                "accessibility_score": 7.5,
                "risk_score": 2.5
            },
            {
                "h3_id": "8a1fb46622dffff",
                "city": "",  # Empty city
                "pop_density": 12000,
                "income_proxy": 6500000,
                "competitor_count": 3,
                "accessibility_score": 7.5,
                "risk_score": 2.5
            }
        ],
        "boundary_values": {
            "pop_density": {"min": 0, "max": 50000, "invalid": [-1, 100000]},
            "income_proxy": {"min": 0, "max": 20000000, "invalid": [-1, 50000000]},
            "competitor_count": {"min": 0, "max": 100, "invalid": [-1, 1000]},
            "accessibility_score": {"min": 0.0, "max": 10.0, "invalid": [-1.0, 15.0]},
            "risk_score": {"min": 0.0, "max": 10.0, "invalid": [-1.0, 15.0]}
        }
    }


@pytest.fixture
def scoring_test_scenarios():
    """Provide test scenarios for scoring algorithm testing."""
    return {
        "high_score_scenarios": [
            {
                "description": "Premium location",
                "pop_density": 18000,
                "income_proxy": 9000000,
                "competitor_count": 1,
                "accessibility_score": 9.5,
                "risk_score": 1.0,
                "expected_range": (80, 100)
            }
        ],
        "medium_score_scenarios": [
            {
                "description": "Average location",
                "pop_density": 10000,
                "income_proxy": 5000000,
                "competitor_count": 5,
                "accessibility_score": 6.0,
                "risk_score": 4.0,
                "expected_range": (40, 70)
            }
        ],
        "low_score_scenarios": [
            {
                "description": "Poor location",
                "pop_density": 2000,
                "income_proxy": 2500000,
                "competitor_count": 15,
                "accessibility_score": 2.0,
                "risk_score": 8.0,
                "expected_range": (0, 40)
            }
        ],
        "edge_cases": [
            {
                "description": "All zeros",
                "pop_density": 0,
                "income_proxy": 0,
                "competitor_count": 0,
                "accessibility_score": 0.0,
                "risk_score": 0.0,
                "expected_range": (0, 50)
            },
            {
                "description": "Maximum values",
                "pop_density": 25000,
                "income_proxy": 15000000,
                "competitor_count": 0,
                "accessibility_score": 10.0,
                "risk_score": 0.0,
                "expected_range": (80, 100)
            }
        ]
    }


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Set up test environment variables."""
    os.environ['TESTING'] = 'true'
    os.environ['DATABASE_URL'] = 'sqlite:///./test.db'
    os.environ['SECRET_KEY'] = 'test-secret-key'
    os.environ['JWT_SECRET_KEY'] = 'test-jwt-secret'
    os.environ['REDIS_URL'] = 'redis://localhost:6379/1'  # Test Redis DB
    os.environ['ENABLE_RATE_LIMITING'] = 'false'  # Disable for testing
    os.environ['LOG_LEVEL'] = 'WARNING'  # Reduce log noise in tests
    
    yield
    
    # Cleanup
    test_files = ['./test.db', './test.db-journal', './test.db-wal', './test.db-shm']
    for file in test_files:
        if os.path.exists(file):
            try:
                os.remove(file)
            except (OSError, PermissionError):
                pass  # Ignore cleanup errors


# Performance testing fixtures
@pytest.fixture
def performance_monitor():
    """Monitor performance metrics during tests."""
    import psutil
    import time
    
    class PerformanceMonitor:
        def __init__(self):
            self.process = psutil.Process()
            self.start_time = None
            self.start_memory = None
            self.start_cpu = None
            
        def start(self):
            self.start_time = time.time()
            self.start_memory = self.process.memory_info().rss
            self.start_cpu = self.process.cpu_percent()
            
        def stop(self):
            end_time = time.time()
            end_memory = self.process.memory_info().rss
            end_cpu = self.process.cpu_percent()
            
            return {
                "duration": end_time - self.start_time,
                "memory_delta": end_memory - self.start_memory,
                "cpu_usage": end_cpu,
                "peak_memory": self.process.memory_info().peak_wss if hasattr(self.process.memory_info(), 'peak_wss') else end_memory
            }
    
    return PerformanceMonitor()


@pytest.fixture
def load_test_config():
    """Configuration for load testing."""
    return {
        "concurrent_users": 10,
        "requests_per_user": 5,
        "ramp_up_time": 2,  # seconds
        "test_duration": 30,  # seconds
        "acceptable_response_time": 2.0,  # seconds
        "acceptable_error_rate": 0.05,  # 5%
        "memory_limit": 500 * 1024 * 1024,  # 500MB
    }
