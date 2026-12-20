import h3

def test_h3_conversion():
    h3_id = '8a1fb46622dffff'
    try:
        lat, lon = h3.h3_to_geo(h3_id)
        print(f'H3 ID: {h3_id}')
        print(f'Lat: {lat}, Lon: {lon}')
        return True
    except Exception as e:
        print(f'Error converting H3 ID {h3_id}: {e}')
        return False

if __name__ == '__main__':
    test_h3_conversion()