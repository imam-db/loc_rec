import h3
from app.core.database import get_db_context
from app.models.geo import GeoHexFeature

def get_valid_coordinates():
    with get_db_context() as db:
        hex_feature = db.query(GeoHexFeature).first()
        if hex_feature:
            print(f'H3 ID: {hex_feature.h3_id}')
            lat, lon = h3.h3_to_geo(hex_feature.h3_id)
            print(f'Coordinates: lat={lat}, lon={lon}')
            return lat, lon
        else:
            print('No hex features found in database')
            return None, None

if __name__ == '__main__':
    get_valid_coordinates()