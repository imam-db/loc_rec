import h3
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Koordinat lokasi B
lat = -7.285
lon = 112.8

# Convert ke H3 ID dengan resolusi 8
h3_id = h3.geo_to_h3(lat, lon, 8)
print(f"H3 ID untuk lokasi B ({lat}, {lon}): {h3_id}")

# Database connection using SQLAlchemy
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    # Fallback to individual components
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME", "location_recommendation")
    db_user = os.getenv("DB_USER", "postgres")
    db_password = os.getenv("DB_PASSWORD", "postgres")
    DATABASE_URL = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

try:
    with SessionLocal() as session:
        # Check if data already exists
        result = session.execute(
            text("SELECT h3_id FROM geo_hex_features WHERE h3_id = :h3_id"),
            {"h3_id": h3_id}
        )
        existing = result.fetchone()
        
        if existing:
            print(f"Data sudah ada untuk H3 ID: {h3_id}")
        else:
            # Insert data ke geo_hex_features
             session.execute(
                 text("""
                 INSERT INTO geo_hex_features (
                     h3_id, city, pop_density, income_proxy, competitor_count, 
                     accessibility_score, risk_score
                 ) VALUES (:h3_id, :city, :pop_density, :income_proxy, :competitor_count, 
                          :accessibility_score, :risk_score)
                 """),
                 {
                     "h3_id": h3_id,
                     "city": 'surabaya',
                     "pop_density": 8500,  # Population density (sedikit lebih rendah dari lokasi A)
                     "income_proxy": 5200000,  # Income proxy
                     "competitor_count": 3,  # Competitor count
                     "accessibility_score": 7.5,  # Accessibility score
                     "risk_score": 3.2  # Risk score
                 }
             )
            print(f"✓ Data hex features ditambahkan untuk H3 ID: {h3_id}")
            
            # Insert data ke hex_scores untuk berbagai kategori
            categories = ['coffee_shop', 'restaurant', 'laundry', 'barbershop', 'fried_chicken']
            scores = [72.5, 68.0, 75.0, 70.0, 74.0]  # Skor untuk masing-masing kategori
            
            for category, score in zip(categories, scores):
                session.execute(
                    text("""
                    INSERT INTO hex_scores (
                        h3_id, category, score, created_at
                    ) VALUES (:h3_id, :category, :score, :created_at)
                    """),
                    {
                        "h3_id": h3_id,
                        "category": category,
                        "score": score,
                        "created_at": datetime.now()
                    }
                )
                print(f"✓ Skor {category}: {score}")
        
        # Commit changes
        session.commit()
        print(f"\n✅ Data berhasil ditambahkan untuk koordinat ({lat}, {lon})")
        print(f"H3 ID: {h3_id}")
        print(f"Test URL: http://localhost:8000/api/v1/locations/analyze?lat={lat}&lon={lon}&category=coffee_shop")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()