import sqlite3

con = sqlite3.connect("users.db")
cur = con.cursor()

cur.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE,
    password TEXT
)
""")

con.commit()
con.close()

print("Database created successfully")
