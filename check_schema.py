"""
Quick script to check database schema
"""
import sqlite3

conn = sqlite3.connect('city_police.db')
cursor = conn.cursor()

print("=== car_discs table columns ===")
cursor.execute("PRAGMA table_info(car_discs)")
columns = cursor.fetchall()
for col in columns:
    print(f"{col[0]}: {col[1]} ({col[2]})")

print("\n=== driving_licenses table columns ===")
cursor.execute("PRAGMA table_info(driving_licenses)")
columns = cursor.fetchall()
for col in columns:
    print(f"{col[0]}: {col[1]} ({col[2]})")

conn.close()
