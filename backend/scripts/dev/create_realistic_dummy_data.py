#!/usr/bin/env python3
"""
Script to create realistic dummy data for Location Intelligence API
with proper area names and comprehensive business scenarios
"""

import h3
import random
from datetime import datetime
from sqlalchemy.orm import Session
from app.core.database import get_db_context
from app.models.geo import GeoHexFeature, HexScore
from app.core.config import settings

# Realistic area data for Surabaya
SURABAYA_AREAS = [
    {
        "name": "Ketintang",
        "description": "Area mahasiswa dengan kepadatan tinggi, dekat kampus ITS dan Unair. Banyak kos-kosan dan apartemen mahasiswa.",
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
        "description": "Pusat bisnis dan transportasi utama Surabaya. Stasiun kereta api, terminal bus, dan banyak perkantoran. Traffic tinggi sepanjang hari.",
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
        "description": "Jantung kota Surabaya dengan Tunjungan Plaza, hotel mewah, dan pusat perbelanjaan. Daya beli sangat tinggi.",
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
        "description": "Area residensial keluarga menengah dengan banyak perumahan. Dekat pasar tradisional dan sekolah-sekolah.",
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
        "description": "Area berkembang dengan mix mahasiswa dan keluarga muda. Dekat ITS dan banyak cafe serta restoran.",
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
        "description": "Area elite dengan rumah mewah dan apartemen premium. Target market kelas atas dengan daya beli tinggi.",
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
        "description": "Area industri dengan banyak pabrik dan perumahan karyawan. Potensi besar untuk layanan sehari-hari.",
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
        "description": "Area suburban yang berkembang pesat dengan banyak perumahan baru dan keluarga muda profesional.",
        "lat": -7.295,
        "lon": 112.765,
        "pop_density": 7200,
        "income_proxy": 5500000,
        "accessibility_score": 8.0,
        "risk_score": 2.8,
        "characteristics": "middle_residential"
    }
]

# Business category scoring logic based on area characteristics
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

def create_hex_geometry(lat: float, lon: float, resolution: int = 8) -> str:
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
    """Calculate realistic competitor count based on area and category"""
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
    """Generate detailed scoring factors with enhanced recommendations"""
    scoring_info = BUSINESS_SCORING[category][area["characteristics"]]
    
    # Generate category-specific recommendation
    recommendation = generate_category_recommendation(area, category, score)
    
    return {
        "population_density": {
            "value": area["pop_density"],
            "score": min(100, (area["pop_density"] / 150)),  # Normalize to 0-100
            "weight": 0.25,
            "description": f"Kepadatan {area['pop_density']:,} orang/km²"
        },
        "income_level": {
            "value": area["income_proxy"],
            "score": min(100, (area["income_proxy"] / 150000)),  # Normalize to 0-100
            "weight": 0.25,
            "description": f"Rata-rata pendapatan Rp {area['income_proxy']:,}/bulan"
        },
        "competition": {
            "value": competitor_count,
            "score": max(0, 100 - (competitor_count * 5)),  # More competitors = lower score
            "weight": 0.20,
            "description": f"{competitor_count} kompetitor di sekitar area"
        },
        "accessibility": {
            "value": area["accessibility_score"],
            "score": area["accessibility_score"] * 10,  # Convert 0-10 to 0-100
            "weight": 0.15,
            "description": f"Skor aksesibilitas {area['accessibility_score']}/10"
        },
        "risk_level": {
            "value": area["risk_score"],
            "score": (10 - area["risk_score"]) * 10,  # Lower risk = higher score
            "weight": 0.15,
            "description": f"Tingkat risiko {area['risk_score']}/10"
        },
        "market_fit": {
            "value": scoring_info["base_score"],
            "score": scoring_info["base_score"],
            "weight": 0.0,  # This is already incorporated in base_score
            "description": scoring_info["factors"]
        },
        "recommendation": recommendation
    }

def generate_category_recommendation(area: dict, category: str, score: float) -> str:
    """Generate detailed category-specific recommendations"""
    area_name = area["name"]
    area_desc = area["description"].lower()
    
    if category == "coffee_shop":
        if "mahasiswa" in area_desc or "kampus" in area_desc:
            return f"🎯 EXCELLENT untuk coffee shop di {area_name}! Area mahasiswa dengan demand tinggi untuk tempat nongkrong, belajar, dan meeting. Konsep coworking space + wifi kencang akan sangat laku. Target harga: Rp 15-25k per cup."
        elif "bisnis" in area_desc or "perkantoran" in area_desc:
            return f"☕ BAGUS untuk coffee shop premium di {area_name}. Target pekerja kantoran untuk meeting bisnis dan break time. Fokus pada kualitas kopi dan suasana profesional. Target harga: Rp 25-40k per cup."
        else:
            return f"☕ CUKUP BAIK untuk coffee shop di {area_name}. Fokus pada konsep family-friendly dengan menu makanan ringan. Target harga: Rp 20-30k per cup."
    
    elif category == "laundry":
        if "mahasiswa" in area_desc or "kos" in area_desc:
            return f"🧺 PERFECT untuk laundry di {area_name}! Banyak mahasiswa dan anak kos yang pasti butuh layanan laundry. Fokus pada harga terjangkau dan layanan kilat. Target: Rp 5-7k/kg, layanan 24 jam."
        elif "perumahan" in area_desc or "keluarga" in area_desc:
            return f"🏠 EXCELLENT untuk laundry di {area_name}. Keluarga sibuk butuh layanan praktis. Tawarkan paket keluarga dan layanan antar-jemput. Target: Rp 6-8k/kg dengan layanan premium."
        else:
            return f"🧺 BAIK untuk laundry di {area_name}. Fokus pada layanan express dan pickup untuk pekerja sibuk. Target: Rp 7-10k/kg dengan layanan cepat."
    
    elif category == "restaurant":
        if "shopping" in area_desc or "plaza" in area_desc:
            return f"🍽️ EXCELLENT untuk restaurant di {area_name}! Area komersial dengan traffic pengunjung tinggi. Fokus pada menu variatif dan suasana nyaman untuk keluarga. Target: Rp 50-100k per orang."
        elif "bisnis" in area_desc:
            return f"🍽️ BAGUS untuk restaurant di {area_name}. Target lunch crowd dan business meeting. Menu cepat saji berkualitas dan private dining. Target: Rp 40-80k per orang."
        else:
            return f"🍽️ BAIK untuk restaurant di {area_name}. Fokus pada konsep keluarga dan casual dining dengan harga terjangkau. Target: Rp 30-60k per orang."
    
    elif category == "barbershop":
        if "elite" in area_desc or "mewah" in area_desc:
            return f"✂️ EXCELLENT untuk barbershop premium di {area_name}! Target market kelas atas yang peduli penampilan. Layanan lengkap dengan treatment rambut dan wajah. Target: Rp 100-200k per treatment."
        elif "mahasiswa" in area_desc:
            return f"✂️ BAGUS untuk barbershop di {area_name}. Target mahasiswa dengan harga terjangkau tapi tetap trendy. Fokus pada gaya rambut modern. Target: Rp 25-50k per potong."
        else:
            return f"✂️ BAIK untuk barbershop di {area_name}. Fokus pada layanan cepat dan berkualitas untuk pekerja. Target: Rp 30-60k per potong."
    
    elif category == "fried_chicken":
        if "mahasiswa" in area_desc or "keluarga" in area_desc:
            return f"🍗 EXCELLENT untuk fried chicken di {area_name}! Target mahasiswa dan keluarga yang suka makanan praktis dan enak. Fokus pada porsi besar dan harga terjangkau. Target: Rp 15-25k per porsi."
        elif "traffic" in area_desc:
            return f"🍗 BAGUS untuk fried chicken di {area_name}. Area dengan traffic tinggi cocok untuk takeaway dan delivery. Fokus pada layanan cepat. Target: Rp 20-30k per porsi."
        else:
            return f"🍗 BAIK untuk fried chicken di {area_name}. Fokus pada delivery dan family pack dengan promo menarik. Target: Rp 18-28k per porsi."
    
    return f"Lokasi memiliki potensi untuk {category} di {area_name} dengan skor {score:.1f}."

def create_realistic_data():
    """Create realistic dummy data for all areas and categories"""
    print("🚀 Creating realistic dummy data for Location Intelligence API...")
    
    with get_db_context() as db:
        # Clear existing data
        print("🧹 Clearing existing data...")
        db.query(HexScore).delete()
        db.query(GeoHexFeature).delete()
        db.commit()
        
        # Create hex features for each area
        print("📍 Creating hex features...")
        hex_features = []
        
        for area in SURABAYA_AREAS:
            wkt_geom, h3_id = create_hex_geometry(area["lat"], area["lon"])
            
            hex_feature = GeoHexFeature(
                h3_id=h3_id,
                city="Surabaya",
                area_name=area["name"],
                geom=f"SRID=4326;{wkt_geom}",
                pop_density=area["pop_density"],
                income_proxy=area["income_proxy"],
                competitor_count=0,  # Will be set per category
                accessibility_score=area["accessibility_score"],
                risk_score=area["risk_score"]
            )
            
            hex_features.append((hex_feature, area))
            db.add(hex_feature)
        
        db.commit()
        print(f"✅ Created {len(hex_features)} hex features")
        
        # Create scores for each category
        print("📊 Creating business category scores...")
        total_scores = 0
        
        for category in settings.SUPPORTED_BUSINESS_CATEGORIES:
            print(f"  Processing {category}...")
            
            for hex_feature, area in hex_features:
                # Calculate competitor count for this category
                competitor_count = calculate_competitor_count(area["characteristics"], category)
                
                # Get base score from business logic
                base_score = BUSINESS_SCORING[category][area["characteristics"]]["base_score"]
                
                # Add some randomization (±5 points)
                final_score = max(0, min(100, base_score + random.randint(-5, 5)))
                
                # Generate detailed factors
                factors = generate_detailed_factors(area, category, final_score, competitor_count)
                
                # Calculate confidence based on data quality
                confidence = min(1.0, 0.8 + (final_score / 500))  # Higher scores = higher confidence
                
                # Create hex score record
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
        
        # Print summary
        print("\n📋 Data Summary:")
        print(f"  Areas: {len(SURABAYA_AREAS)}")
        print(f"  Categories: {len(settings.SUPPORTED_BUSINESS_CATEGORIES)}")
        print(f"  Total Scores: {total_scores}")
        
        print("\n🏆 Top Areas by Category:")
        for category in settings.SUPPORTED_BUSINESS_CATEGORIES:
            top_scores = db.query(HexScore).filter(
                HexScore.category == category
            ).order_by(HexScore.score.desc()).limit(3).all()
            
            print(f"\n  {category.upper()}:")
            for i, score in enumerate(top_scores, 1):
                # Find area name
                area_name = "Unknown"
                for area in SURABAYA_AREAS:
                    wkt_geom, h3_id = create_hex_geometry(area["lat"], area["lon"])
                    if h3_id == score.h3_id:
                        area_name = area["name"]
                        break
                
                print(f"    {i}. {area_name}: {score.score:.1f} points")
                print(f"       {score.factors['market_fit']['description']}")
        
        print("\n🎉 Realistic dummy data created successfully!")
        print("\n💡 Next steps:")
        print("  1. Test the heatmap API with new data")
        print("  2. Check the frontend visualization")
        print("  3. Verify area names are displayed correctly")

if __name__ == "__main__":
    create_realistic_data()