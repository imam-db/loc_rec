import psycopg2
import h3

def check_h3_ids():
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(
            host="localhost",
            database="location_intelligence",
            user="postgres",
            password="123456"
        )
        cur = conn.cursor()
        
        # Get all h3_ids from geo_hex_features
        cur.execute("SELECT h3_id, city FROM geo_hex_features ORDER BY h3_id")
        hex_features = cur.fetchall()
        
        print("Available H3 IDs in geo_hex_features:")
        for h3_id, city in hex_features:
            # Convert h3_id to lat/lon
            lat, lon = h3.h3_to_geo(h3_id)
            print(f"H3 ID: {h3_id}, City: {city}, Lat: {lat:.6f}, Lon: {lon:.6f}")
        
        # Get all h3_ids from hex_scores
        cur.execute("SELECT DISTINCT h3_id, category FROM hex_scores ORDER BY h3_id, category")
        hex_scores = cur.fetchall()
        
        print("\nAvailable H3 IDs in hex_scores:")
        for h3_id, category in hex_scores:
            lat, lon = h3.h3_to_geo(h3_id)
            print(f"H3 ID: {h3_id}, Category: {category}, Lat: {lat:.6f}, Lon: {lon:.6f}")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_h3_ids()