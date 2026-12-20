import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="location_intelligence",
    user="postgres",
    password="123456"
)
cursor = conn.cursor()

cursor.execute("""
    SELECT column_name, data_type, is_nullable 
    FROM information_schema.columns 
    WHERE table_name = 'geo_hex_features'
    ORDER BY ordinal_position
""")

columns = cursor.fetchall()
print('Columns in geo_hex_features:')
for col in columns:
    print(f'  {col[0]} ({col[1]}) - nullable: {col[2]}')

conn.close()