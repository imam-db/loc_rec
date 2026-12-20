from app.core.database import SessionLocal
from app.models.geo import GeoHexFeature, HexScore

def check_geo_data():
    db = SessionLocal()
    try:
        # Check GeoHexFeature data
        features = db.query(GeoHexFeature).limit(10).all()
        print(f'Found {len(features)} GeoHexFeature records')
        
        if features:
            for f in features:
                print(f'H3: {f.h3_id}, City: {f.city}')
        else:
            print('No GeoHexFeature data found!')
            
        # Check cities available
        cities = db.query(GeoHexFeature.city).distinct().all()
        print(f'\nAvailable cities: {[city[0] for city in cities]}')
        
        # Check if there's any data that can be joined
        print('\nChecking join between HexScore and GeoHexFeature:')
        joined_data = db.query(HexScore, GeoHexFeature).join(
            GeoHexFeature, HexScore.h3_id == GeoHexFeature.h3_id
        ).limit(5).all()
        
        print(f'Found {len(joined_data)} joined records')
        for score, feature in joined_data:
            print(f'H3: {score.h3_id}, Category: {score.category}, City: {feature.city}')
            
    finally:
        db.close()

if __name__ == '__main__':
    check_geo_data()