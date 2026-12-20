from app.core.database import get_db_context
from app.models.geo import HexScore, GeoHexFeature
from sqlalchemy import distinct, func

def check_available_data():
    with get_db_context() as db:
        # Get available cities
        cities = db.query(distinct(GeoHexFeature.city)).all()
        print('Available cities:', [c[0] for c in cities])
        
        # Get available categories
        categories = db.query(distinct(HexScore.category)).all()
        print('Available categories:', [c[0] for c in categories])
        
        # Get count of data for each city-category combination
        print('\nData availability:')
        for city in cities:
            for category in categories:
                count = db.query(HexScore).join(
                    GeoHexFeature, HexScore.h3_id == GeoHexFeature.h3_id
                ).filter(
                    func.lower(GeoHexFeature.city) == city[0].lower(),
                    HexScore.category == category[0]
                ).count()
                if count > 0:
                    print(f'  {city[0]} + {category[0]}: {count} records')

if __name__ == '__main__':
    check_available_data()