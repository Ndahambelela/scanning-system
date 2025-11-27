"""
Test the login function directly
"""
import sqlite3
import hashlib

class TestSystem:
    def __init__(self):
        self.db_name = "city_police.db"
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password, hashed_password):
        return self.hash_password(password) == hashed_password
    
    def login(self, username, password, role="admin"):
        """Authenticate user login"""
        try:
            conn = sqlite3.connect(self.db_name)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if role == "admin":
                print(f"Attempting login for username: {username}")
                cursor.execute("SELECT id, username, password_hash FROM admins WHERE username = ?", (username,))
                user = cursor.fetchone()
                print(f"User found: {user is not None}")
                
                if user:
                    password_match = self.verify_password(password, user['password_hash'])
                    print(f"Password match: {password_match}")
                    print(f"Stored hash: {user['password_hash'][:40]}...")
                    print(f"Input hash: {self.hash_password(password)[:40]}...")
                    if password_match:
                        print(f"Login successful!")
                        return True, (user['id'], user['username'])
                    else:
                        print(f"Password does not match")
                else:
                    print(f"User not found")
            
            return False, None
            
        except Exception as e:
            print(f"Login error: {str(e)}")
            return False, None
        finally:
            if 'conn' in locals():
                conn.close()

# Test the login
print("="*50)
print("TESTING LOGIN FUNCTION")
print("="*50)
system = TestSystem()
username = "admin/citypolice"
password = "admin123"

print(f"\nTesting with:")
print(f"  Username: {username}")
print(f"  Password: {password}")
print()

success, user = system.login(username, password, "admin")

print()
print("="*50)
if success:
    print("✓ LOGIN TEST PASSED!")
    print(f"User ID: {user[0]}, Username: {user[1]}")
else:
    print("✗ LOGIN TEST FAILED!")
print("="*50)
