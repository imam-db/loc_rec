from fastapi import FastAPI
import os
import sys

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

app = FastAPI()

@app.get("/test")
def test_endpoint():
    """Simple test endpoint without any database dependency"""
    return {"status": "success", "message": "Test endpoint working"}

@app.get("/test-db")
def test_db_endpoint():
    """Test database connection without geo models"""
    try:
        # Import database components
        from sqlalchemy import create_engine, text
        from sqlalchemy.orm import sessionmaker
        
        # Create engine directly
        DATABASE_URL = "postgresql://postgres:123456@localhost:5432/location_intelligence"
        engine = create_engine(DATABASE_URL)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        # Test connection
        db = SessionLocal()
        result = db.execute(text("SELECT 1 as test"))
        row = result.fetchone()
        db.close()
        
        return {"status": "success", "result": row[0] if row else None}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)