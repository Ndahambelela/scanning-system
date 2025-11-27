import sqlite3

conn = sqlite3.connect('city_police.db')
cursor = conn.cursor()

# Check for any records in car_discs
cursor.execute('SELECT COUNT(*) FROM car_discs')
count = cursor.fetchone()[0]
print(f"Total car discs: {count}")

# Try to run the actual query used by get_all_car_discs
try:
    cursor.execute('''
        SELECT id, plate_number, owner_name, owner_id_number, vehicle_make, 
               date_issued, date_expires, status, qr_code_file, qr_code_data
        FROM car_discs 
        ORDER BY date_issued DESC
    ''')
    results = cursor.fetchall()
    print(f"Query successful! Retrieved {len(results)} records")
    if results:
        print(f"First record columns: {len(results[0])} columns")
except Exception as e:
    print(f"Query error: {e}")

conn.close()
