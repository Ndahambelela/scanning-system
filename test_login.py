import sqlite3
import hashlib

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

# Check what's in the database
conn = sqlite3.connect('city_police.db')
cursor = conn.cursor()

cursor.execute('SELECT username, password_hash FROM admins')
print("Database contents:")
for row in cursor.fetchall():
    print(f"  Username: {row[0]}")
    print(f"  Stored Hash: {row[1]}")
    print()

# Check what admin123 should hash to
test_password = "admin123"
correct_hash = hash_password(test_password)
print(f"admin123 should hash to: {correct_hash}")
print()

# Check if they match
cursor.execute('SELECT password_hash FROM admins WHERE username = ?', ("admin/citypolice",))
stored = cursor.fetchone()
if stored:
    if stored[0] == correct_hash:
        print("✓ Password hash MATCHES - Login should work!")
    else:
        print("✗ Password hash DOES NOT MATCH - This is the problem!")
        print(f"  Expected: {correct_hash}")
        print(f"  Got:      {stored[0]}")
else:
    print("✗ Admin user not found!")

conn.close()
