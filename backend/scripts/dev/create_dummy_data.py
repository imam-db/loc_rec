from sqlalchemy import create_engine, text
from app.core.config import settings
from app.core.database import Base
from app.models.geo import GeoHexFeature, HexScore

def create_tables_and_dummy_data():
    engine = create_engine(settings.DATABASE_URL)
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    print('✅ Tables created successfully')
    
    # Verify tables exist
    with engine.connect() as conn:
        result = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_name LIKE 'geo%';"))
        tables = [row[0] for row in result.fetchall()]
        print(f'✅ Available geo tables: {tables}')
        
        # Insert dummy data for Surabaya
        dummy_data = [
            {
                'h3_id': '8a1fb46622dffff',
                'city': 'Surabaya',
                'geom': 'POLYGON((112.7521 -7.2575, 112.7531 -7.2575, 112.7531 -7.2585, 112.7521 -7.2585, 112.7521 -7.2575))',
                'pop_density': 8500,
                'income_proxy': 5000000,
                'competitor_count': 15,
                'accessibility_score': 8.0,
                'risk_score': 3.0
            },
            {
                'h3_id': '8a1fb46622e7fff',
                'city': 'Surabaya',
                'geom': 'POLYGON((112.7621 -7.2675, 112.7631 -7.2675, 112.7631 -7.2685, 112.7621 -7.2685, 112.7621 -7.2675))',
                'pop_density': 7200,
                'income_proxy': 4500000,
                'competitor_count': 12,
                'accessibility_score': 7.5,
                'risk_score': 2.5
            },
            {
                'h3_id': '8a1fb46622effff',
                'city': 'Surabaya',
                'geom': 'POLYGON((112.7421 -7.2475, 112.7431 -7.2475, 112.7431 -7.2485, 112.7421 -7.2485, 112.7421 -7.2475))',
                'pop_density': 9100,
                'income_proxy': 6000000,
                'competitor_count': 20,
                'accessibility_score': 9.0,
                'risk_score': 2.0
            },
            {
                'h3_id': '8a1fb46622f7fff',
                'city': 'Surabaya',
                'geom': 'POLYGON((112.7321 -7.2375, 112.7331 -7.2375, 112.7331 -7.2385, 112.7321 -7.2385, 112.7321 -7.2375))',
                'pop_density': 6800,
                'income_proxy': 4000000,
                'competitor_count': 8,
                'accessibility_score': 7.0,
                'risk_score': 4.0
            },
            {
                'h3_id': '8a1fb46622fffff',
                'city': 'Surabaya',
                'geom': 'POLYGON((112.7721 -7.2775, 112.7731 -7.2775, 112.7731 -7.2785, 112.7721 -7.2785, 112.7721 -7.2775))',
                'pop_density': 7800,
                'income_proxy': 5500000,
                'competitor_count': 18,
                'accessibility_score': 8.5,
                'risk_score': 2.5
            }
        ]
        
        for data in dummy_data:
            conn.execute(text(
                '''INSERT INTO geo_hex_features 
                   (h3_id, city, geom, pop_density, income_proxy, 
                    competitor_count, accessibility_score, risk_score, updated_at) 
                   VALUES (:h3_id, :city, ST_GeomFromText(:geom, 4326), :pop_density, 
                           :income_proxy, :competitor_count, :accessibility_score, :risk_score, NOW())
                   ON CONFLICT (h3_id) DO NOTHING'''
            ), data)
        
        conn.commit()
        print(f'✅ Added {len(dummy_data)} dummy records for Surabaya')
        
        # Verify data was inserted
        result = conn.execute(text("SELECT COUNT(*) FROM geo_hex_features WHERE city = 'Surabaya'"))
        count = result.fetchone()[0]
        print(f'✅ Total Surabaya records in database: {count}')
        
        # Show sample data
        result = conn.execute(text("SELECT h3_id, city, pop_density, income_proxy FROM geo_hex_features WHERE city = 'Surabaya' LIMIT 3"))
        print('\n✅ Sample data:')
        for row in result.fetchall():
            print(f'  H3: {row[0]}, City: {row[1]}, Pop: {row[2]}, Income: {row[3]}')

if __name__ == '__main__':
    create_tables_and_dummy_data()