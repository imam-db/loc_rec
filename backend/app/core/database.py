import logging
from typing import Generator
from contextlib import contextmanager

from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.exceptions import DatabaseConnectionError

# Configure logging
logger = logging.getLogger(__name__)

# Create engine with connection pooling
engine = create_engine(
    str(settings.SQLALCHEMY_DATABASE_URI),
    # Connection pool settings
    poolclass=QueuePool,
    pool_size=10,  # Number of connections to maintain in the pool
    max_overflow=20,  # Additional connections that can be created on demand
    pool_pre_ping=True,  # Validate connections before use
    pool_recycle=3600,  # Recycle connections after 1 hour
    # Performance settings
    echo=False,  # Set to True for SQL query logging in development
    echo_pool=False,  # Set to True for connection pool logging
    # Connection timeout
    connect_args={
        "connect_timeout": 10,
        "application_name": "location_intelligence_api"
    }
)

# Add connection event listeners for monitoring
@event.listens_for(engine, "connect")
def receive_connect(dbapi_connection, connection_record):
    """Log successful database connections"""
    logger.debug("Database connection established")

@event.listens_for(engine, "checkout")
def receive_checkout(dbapi_connection, connection_record, connection_proxy):
    """Log connection checkout from pool"""
    logger.debug("Connection checked out from pool")

@event.listens_for(engine, "checkin")
def receive_checkin(dbapi_connection, connection_record):
    """Log connection checkin to pool"""
    logger.debug("Connection checked in to pool")

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=engine,
    expire_on_commit=False  # Keep objects accessible after commit
)

Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency to get database session with proper error handling
    """
    db = None
    try:
        db = SessionLocal()
        yield db
    except SQLAlchemyError as e:
        logger.error(f"Database session error: {str(e)}")
        if db:
            db.rollback()
        raise DatabaseConnectionError("session creation")
    except Exception as e:
        logger.error(f"Unexpected error in database session: {str(e)}")
        if db:
            db.rollback()
        raise
    finally:
        if db:
            db.close()


@contextmanager
def get_db_context():
    """
    Context manager for database sessions (for use outside of FastAPI dependencies)
    """
    db = None
    try:
        db = SessionLocal()
        yield db
        db.commit()
    except SQLAlchemyError as e:
        logger.error(f"Database context error: {str(e)}")
        if db:
            db.rollback()
        raise DatabaseConnectionError("context session")
    except Exception as e:
        logger.error(f"Unexpected error in database context: {str(e)}")
        if db:
            db.rollback()
        raise
    finally:
        if db:
            db.close()


def check_database_health() -> dict:
    """
    Check database connection health
    Returns dict with connection status and pool info
    """
    try:
        from sqlalchemy import text
        
        with get_db_context() as db:
            # Simple query to test connection
            result = db.execute(text("SELECT 1")).scalar()
            
            # Get pool status
            pool = engine.pool
            pool_status = {
                "size": pool.size(),
                "checked_in": pool.checkedin(),
                "checked_out": pool.checkedout(),
                "overflow": pool.overflow()
            }
            
            return {
                "status": "healthy" if result == 1 else "unhealthy",
                "pool_info": pool_status,
                "connection_test": "passed" if result == 1 else "failed"
            }
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "connection_test": "failed"
        }