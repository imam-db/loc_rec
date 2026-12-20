import sqlite3

conn = sqlite3.connect('test.db')
cursor = conn.cursor()

# Check available tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print('Available tables:')
for table in tables:
    print(f'  - {table[0]}')

# Check if we have any geo_hex_features data
try:
    cursor.execute("SELECT COUNT(*) FROM geo_hex_features LIMIT 1")
    count = cursor.fetchone()[0]
    print(f'\nGeo hex features count: {count}')
    
    if count > 0:
        cursor.execute("SELECT h3_id, lat, lon FROM geo_hex_features LIMIT 5")
        results = cursor.fetchall()
        print('\nAvailable coordinates:')
        for h3_id, lat, lon in results:
            print(f'  h3_id: {h3_id}, lat: {lat}, lon: {lon}')
except Exception as e:
    print(f'Error checking geo_hex_features: {e}')

conn.close()