import sqlite3

conn = sqlite3.connect('city_police.db')
cursor = conn.cursor()
cursor.execute('SELECT username, password_hash FROM admins')
print('Admins in database:')
for row in cursor.fetchall():
    print(f'  Username: {row[0]}')
    print(f'  Password Hash: {row[1][:20]}...')
conn.close()
