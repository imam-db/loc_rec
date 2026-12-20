import psycopg2
import h3
from datetime import datetime

def fix_surabaya_data():
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(
            host="localhost",
            database="location_intelligence",
            user="postgres",
            password="123456"
        )
        cur = conn.cursor()
        
        # Clear existing data
        cur.execute("DELETE FROM hex_scores")
        cur.execute("DELETE FROM geo_hex_features")
        print("Cleared existing data")
        
        # Surabaya coordinates
        surabaya_coords = [
            (-7.2575, 112.7521),  # Surabaya center
            (-7.2492, 112.7508),  # Gubeng area
            (-7.2754, 112.7688),  # Wonokromo area
            (-7.2383, 112.7589),  # Tegalsari area
            (-7.2654, 112.7421),  # Genteng area
        ]
        
        current_time = datetime.now()
        
        # Add geo_hex_features for Surabaya
        for i, (lat, lon) in enumerate(surabaya_coords):
            h3_id = h3.geo_to_h3(lat, lon, 8)  # Resolution 8
            
            # Get hex boundary as polygon
            hex_boundary = h3.h3_to_geo_boundary(h3_id, geo_json=True)
            
            # Create WKT polygon from boundary coordinates
            coords_str = ', '.join([f"{coord[0]} {coord[1]}" for coord in hex_boundary])
            # Close the polygon by adding the first point at the end
            first_coord = hex_boundary[0]
            coords_str += f", {first_coord[0]} {first_coord[1]}"
            polygon_wkt = f"POLYGON(({coords_str}))"
            
            cur.execute("""
                INSERT INTO geo_hex_features (
                    h3_id, city, geom, pop_density, income_proxy, 
                    competitor_count, accessibility_score, risk_score, 
                    updated_at, area_name
                ) VALUES (
                    %s, %s, ST_SetSRID(ST_GeomFromText(%s), 4326), 
                    %s, %s, %s, %s, %s, %s, %s
                )
                ON CONFLICT (h3_id) DO UPDATE SET
                    updated_at = EXCLUDED.updated_at
            """, (
                h3_id, 'surabaya', polygon_wkt,
                1200 + i * 100,  # pop_density
                75000 + i * 5000,  # income_proxy
                5 + i,  # competitor_count
                0.7 + i * 0.05,  # accessibility_score
                0.3 - i * 0.02,  # risk_score
                current_time,
                f'Area {i+1}'
            ))
            
            print(f"Added hex feature: {h3_id} at ({lat}, {lon})")
        
        # Add hex_scores for coffee shops
        cur.execute("SELECT h3_id FROM geo_hex_features")
        h3_ids = [row[0] for row in cur.fetchall()]
        
        for h3_id in h3_ids:
            cur.execute("""
                INSERT INTO hex_scores (
                    h3_id, category, score, factors, confidence, created_at
                ) VALUES (
                    %s, %s, %s, %s, %s, %s
                )
                ON CONFLICT (h3_id, category) DO UPDATE SET
                    score = EXCLUDED.score,
                    factors = EXCLUDED.factors,
                    confidence = EXCLUDED.confidence
            """, (
                h3_id, 'coffee_shop', 8.5, 
                '{"population": 0.8, "accessibility": 0.9, "competition": 0.7}',
                0.85, current_time
            ))
        
        conn.commit()
        print(f"Added {len(h3_ids)} hex scores for coffee shops")
        
        # Verify data
        cur.execute("SELECT COUNT(*) FROM geo_hex_features WHERE city = 'surabaya'")
        hex_count = cur.fetchone()[0]
        
        cur.execute("SELECT COUNT(*) FROM hex_scores WHERE category = 'coffee_shop'")
        score_count = cur.fetchone()[0]
        
        print(f"\nVerification:")
        print(f"- Hex features in Surabaya: {hex_count}")
        print(f"- Coffee shop scores: {score_count}")
        
        # Show sample coordinates
        cur.execute("""
            SELECT h3_id, ST_Y(ST_Centroid(geom)) as lat, ST_X(ST_Centroid(geom)) as lon 
            FROM geo_hex_features 
            WHERE city = 'surabaya' 
            LIMIT 3
        """)
        
        print("\nSample coordinates for testing:")
        for h3_id, lat, lon in cur.fetchall():
            print(f"H3 ID: {h3_id}, Lat: {lat:.6f}, Lon: {lon:.6f}")
        
        cur.close()
        conn.close()
        
        print("\nSurabaya data fixed successfully!")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    fix_surabaya_data()