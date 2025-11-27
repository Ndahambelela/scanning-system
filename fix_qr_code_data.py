"""
Add missing qr_code_data column to car_discs table
"""
import sqlite3

conn = sqlite3.connect('city_police.db')
cursor = conn.cursor()

print("Adding qr_code_data column to car_discs table...")

try:
    cursor.execute("""
        ALTER TABLE car_discs 
        ADD COLUMN qr_code_data TEXT
    """)
    conn.commit()
    print("✓ Successfully added qr_code_data column to car_discs")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("✓ qr_code_data column already exists")
    else:
        print(f"❌ Error: {e}")

conn.close()
print("\n✅ Database update completed!")
