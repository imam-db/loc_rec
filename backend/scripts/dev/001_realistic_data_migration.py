#!/usr/bin/env python3
"""
Migration script for realistic dummy data
This ensures data persists in Docker containers
"""

import os
import sys
import h3
import random
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Add the parent directory to the path so we can import our models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.geo import GeoHexFeature, HexScore, Base
from app.core.config import settings

# Realistic area data for Surabaya
SURABAYA_AREAS = [
    {
        "name": "Ketintang",
        "description": "Area mahasiswa dengan kepadatan tinggi",
        "lat": -7.282,
        "lon": 112.797,
        "pop_density": 12000,
        "income_proxy": 3500000,
        "accessibility_score": 8.5,
        "risk_score": 3.0,
        "characteristics": "student_area"
    },
    {
        "name": "Gubeng",
        "description": "Pusat bisnis dan perkantoran",
        "lat": -7.265,
        "lon": 112.752,
        "pop_density": 8500,
        "income_proxy": 7500000,
        "accessibility_score": 9.0,
        "risk_score": 2.0,
        "characteristics": "business_district"
    },
    {
        "name": "Tunjungan",
        "description": "Area komersial dan shopping center",
        "lat": -7.258,
        "lon": 112.738,
        "pop_density": 9200,
        "income_proxy": 8200000,
        "accessibility_score": 9.5,
        "risk_score": 1.5,
        "characteristics": "commercial_center"
    },
    {
        "name": "Wonokromo",
        "description": "Area perumahan menengah ke atas",
        "lat": -7.315,
        "lon": 112.728,
        "pop_density": 6800,
        "income_proxy": 6500000,
        "accessibility_score": 7.5,
        "risk_score": 2.5,
        "characteristics": "residential_upscale"
    },
    {
        "name": "Sukolilo",
        "description": "Area teknologi dan kampus ITS",
        "lat": -7.285,
        "lon": 112.795,
        "pop_density": 7500,
        "income_proxy": 4500000,
        "accessibility_score": 7.0,
        "risk_score": 3.5,
        "characteristics": "tech_campus"
    },
    {
        "name": "Darmo",
        "description": "Area elite dan perumahan mewah",
        "lat": -7.285,
        "lon": 112.735,
        "pop_density": 4200,
        "income_proxy": 12000000,
        "accessibility_score": 8.0,
        "risk_score": 1.0,
        "characteristics": "elite_residential"
    },
    {
        "name": "Rungkut",
        "description": "Area industri dan perumahan pekerja",
        "lat": -7.315,
        "lon": 112.785,
        "pop_density": 9800,
        "income_proxy": 4200000,
        "accessibility_score": 6.5,
        "risk_score": 4.0,
        "characteristics": "industrial_residential"
    },
    {
        "name": "Dukuh Pakis",
        "description": "Area perumahan menengah dengan akses baik",
        "lat": -7.295,
        "lon": 112.765,
        "pop_density": 7200,
        "income_proxy": 5500000,
        "accessibility_score": 8.0,
        "risk_score": 2.8,
        "characteristics": "middle_residential"
    }
]

# Business category scoring logic
BUSINESS_SCORING = {
    "coffee_shop": {
        "student_area": {"base_score": 85, "factors": "Banyak mahasiswa yang membutuhkan tempat nongkrong dan belajar"},
        "business_district": {"base_score": 90, "factors": "Pekerja kantoran membutuhkan kopi untuk produktivitas"},
        "commercial_center": {"base_score": 88, "factors": "Pengunjung mall dan shoppers membutuhkan tempat istirahat"},
        "residential_upscale": {"base_score": 75, "factors": "Daya beli tinggi tapi kebutuhan tidak terlalu tinggi"},
        "tech_campus": {"base_score": 82, "factors": "Mahasiswa teknik dan dosen suka kopi untuk fokus"},
        "elite_residential": {"base_score": 70, "factors": "Segmen premium tapi volume rendah"},
        "industrial_residential": {"base_score": 65, "factors": "Daya beli terbatas, lebih suka warung kopi tradisional"},
        "middle_residential": {"base_score": 72, "factors": "Pasar menengah dengan potensi steady customer"}
    },
    "restaurant": {
        "student_area": {"base_score": 88, "factors": "Mahasiswa butuh makan murah dan enak setiap hari"},
        "business_district": {"base_score": 92, "factors": "Pekerja kantoran butuh makan siang dan dinner meeting"},
        "commercial_center": {"base_score": 95, "factors": "Traffic tinggi dari pengunjung mall dan turis"},
        "residential_upscale": {"base_score": 85, "factors": "Keluarga menengah atas suka makan di luar"},
        "tech_campus": {"base_score": 80, "factors": "Mahasiswa dan dosen butuh variasi makanan"},
        "elite_residential": {"base_score": 78, "factors": "Segmen premium tapi kompetisi ketat"},
        "industrial_residential": {"base_score": 82, "factors": "Pekerja industri butuh makan kenyang dengan harga terjangkau"},
        "middle_residential": {"base_score": 85, "factors": "Keluarga menengah sering makan di luar di weekend"}
    },
    "laundry": {
        "student_area": {"base_score": 95, "factors": "Mahasiswa kos pasti butuh laundry, pasar sangat besar"},
        "business_district": {"base_score": 70, "factors": "Pekerja kantoran lebih suka dry cleaning premium"},
        "commercial_center": {"base_score": 65, "factors": "Bukan kebutuhan utama pengunjung mall"},
        "residential_upscale": {"base_score": 60, "factors": "Biasanya punya pembantu atau mesin cuci sendiri"},
        "tech_campus": {"base_score": 90, "factors": "Mahasiswa teknik sibuk, butuh laundry kiloan murah"},
        "elite_residential": {"base_score": 45, "factors": "Segmen ini punya fasilitas laundry pribadi"},
        "industrial_residential": {"base_score": 85, "factors": "Pekerja industri butuh cuci baju kerja yang kotor"},
        "middle_residential": {"base_score": 80, "factors": "Keluarga sibuk butuh bantuan laundry"}
    },
    "barbershop": {
        "student_area": {"base_score": 85, "factors": "Mahasiswa butuh potong rambut murah dan trendy"},
        "business_district": {"base_score": 88, "factors": "Pekerja kantoran butuh grooming untuk penampilan profesional"},
        "commercial_center": {"base_score": 82, "factors": "Pengunjung mall suka grooming sambil shopping"},
        "residential_upscale": {"base_score": 75, "factors": "Lebih suka salon premium atau barbershop eksklusif"},
        "tech_campus": {"base_score": 78, "factors": "Mahasiswa teknik butuh potong rambut praktis"},
        "elite_residential": {"base_score": 65, "factors": "Segmen ini ke salon mewah di hotel atau mall premium"},
        "industrial_residential": {"base_score": 80, "factors": "Pekerja industri butuh potong rambut murah dan cepat"},
        "middle_residential": {"base_score": 85, "factors": "Keluarga menengah butuh barbershop keluarga yang terjangkau"}
    },
    "fried_chicken": {
        "student_area": {"base_score": 92, "factors": "Mahasiswa suka makanan cepat saji yang mengenyangkan"},
        "business_district": {"base_score": 85, "factors": "Pekerja kantoran butuh makan siang cepat"},
        "commercial_center": {"base_score": 90, "factors": "Food court dan pengunjung mall suka fried chicken"},
        "residential_upscale": {"base_score": 70, "factors": "Lebih health conscious, kurang suka fast food"},
        "tech_campus": {"base_score": 88, "factors": "Mahasiswa teknik suka makanan praktis dan enak"},
        "elite_residential": {"base_score": 55, "factors": "Segmen premium lebih pilih makanan sehat"},
        "industrial_residential": {"base_score": 88, "factors": "Pekerja industri suka makanan mengenyangkan dan murah"},
        "middle_residential": {"base_score": 82, "factors": "Keluarga menengah suka fried chicken untuk acara keluarga"}
    }
}

def create_hex_geometry(lat: float, lon: float, resolution: int = 8) -> tuple:
    """Create H3 hexagon geometry as WKT"""
    h3_id = h3.geo_to_h3(lat, lon, resolution)
    boundary = h3.h3_to_geo_boundary(h3_id, geo_json=True)
    
    # Convert to WKT POLYGON format
    coords = []
    for coord in boundary:
        coords.append(f"{coord[1]} {coord[0]}")  # lon lat format for WKT
    coords.append(coords[0])  # Close the polygon
    
    wkt = f"POLYGON(({', '.join(coords)}))"
    return wkt, h3_id

def calculate_competitor_count(area_char: str, category: str) -> int:
    """Calculate realistic competitor count"""
    base_competitors = {
        "coffee_shop": {"student_area": 8, "business_district": 12, "commercial_center": 15},
        "restaurant": {"student_area": 25, "business_district": 30, "commercial_center": 40},
        "laundry": {"student_area": 5, "business_district": 3, "commercial_center": 2},
        "barbershop": {"student_area": 6, "business_district": 8, "commercial_center": 10},
        "fried_chicken": {"student_area": 4, "business_district": 6, "commercial_center": 8}
    }
    
    base = base_competitors.get(category, {}).get(area_char, 5)
    return base + random.randint(-2, 3)

def generate_detailed_factors(area: dict, category: str, score: float, competitor_count: int) -> dict:
    """Generate detailed scoring factors"""
    scoring_info = BUSINESS_SCORING[category][area["characteristics"]]
    
    return {
        "population_density": {
            "value": area["pop_density"],
            "score": min(100, (area["pop_density"] / 150)),
            "weight": 0.25,
            "description": f"Kepadatan {area['pop_density']:,} orang/km²"
        },
        "income_level": {
            "value": area["income_proxy"],
            "score": min(100, (area["income_proxy"] / 150000)),
            "weight": 0.25,
            "description": f"Rata-rata pendapatan Rp {area['income_proxy']:,}/bulan"
        },
        "competition": {
            "value": competitor_count,
            "score": max(0, 100 - (competitor_count * 5)),
            "weight": 0.20,
            "description": f"{competitor_count} kompetitor di sekitar area"
        },
        "accessibility": {
            "value": area["accessibility_score"],
            "score": area["accessibility_score"] * 10,
            "weight": 0.15,
            "description": f"Skor aksesibilitas {area['accessibility_score']}/10"
        },
        "risk_level": {
            "value": area["risk_score"],
            "score": (10 - area["risk_score"]) * 10,
            "weight": 0.15,
            "description": f"Tingkat risiko {area['risk_score']}/10"
        },
        "market_fit": {
            "value": scoring_info["base_score"],
            "score": scoring_info["base_score"],
            "weight": 0.0,
            "description": scoring_info["factors"]
        }
    }

def run_migration(database_url: str = None):
    """Run the migration to create realistic data"""
    if not database_url:
        database_url = settings.DATABASE_URL
    
    print(f"🔄 Running migration with database: {database_url}")
    
    # Create engine and session
    engine = create_engine(database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    with SessionLocal() as db:
        # Check if data already exists
        existing_count = db.query(GeoHexFeature).count()
        if existing_count > 0:
            print(f"⚠️  Found {existing_count} existing records. Skipping migration.")
            print("   Use --force to recreate data.")
            return
        
        print("🚀 Creating realistic dummy data...")
        
        # Create hex features for each area
        hex_features = []
        
        for area in SURABAYA_AREAS:
            wkt_geom, h3_id = create_hex_geometry(area["lat"], area["lon"])
            
            hex_feature = GeoHexFeature(
                h3_id=h3_id,
                city="Surabaya",
                geom=f"SRID=4326;{wkt_geom}",
                pop_density=area["pop_density"],
                income_proxy=area["income_proxy"],
                competitor_count=0,
                accessibility_score=area["accessibility_score"],
                risk_score=area["risk_score"]
            )
            
            hex_features.append((hex_feature, area))
            db.add(hex_feature)
        
        db.commit()
        print(f"✅ Created {len(hex_features)} hex features")
        
        # Create scores for each category
        total_scores = 0
        categories = ["coffee_shop", "restaurant", "laundry", "barbershop", "fried_chicken"]
        
        for category in categories:
            for hex_feature, area in hex_features:
                competitor_count = calculate_competitor_count(area["characteristics"], category)
                base_score = BUSINESS_SCORING[category][area["characteristics"]]["base_score"]
                final_score = max(0, min(100, base_score + random.randint(-5, 5)))
                factors = generate_detailed_factors(area, category, final_score, competitor_count)
                confidence = min(1.0, 0.8 + (final_score / 500))
                
                hex_score = HexScore(
                    h3_id=hex_feature.h3_id,
                    category=category,
                    score=final_score,
                    factors=factors,
                    confidence=confidence
                )
                
                db.add(hex_score)
                total_scores += 1
        
        db.commit()
        print(f"✅ Created {total_scores} category scores")
        print("🎉 Migration completed successfully!")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run realistic data migration")
    parser.add_argument("--database-url", help="Database URL override")
    parser.add_argument("--force", action="store_true", help="Force recreate data")
    
    args = parser.parse_args()
    
    if args.force:
        print("🗑️  Force mode: clearing existing data...")
        engine = create_engine(args.database_url or settings.DATABASE_URL)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        with SessionLocal() as db:
            db.query(HexScore).delete()
            db.query(GeoHexFeature).delete()
            db.commit()
    
    run_migration(args.database_url)