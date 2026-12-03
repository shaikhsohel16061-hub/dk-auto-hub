import sqlite3

conn = sqlite3.connect("dk_auto_hub.db")

cursor = conn.cursor()

# USERS

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT,
    mobile TEXT

)
""")

# SELLER REQUESTS

cursor.execute("""
CREATE TABLE IF NOT EXISTS sell_requests (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    seller_name TEXT,
    seller_mobile TEXT,

    car_model TEXT,
    reg_year TEXT,
    location TEXT,

    description TEXT,

    asking_price TEXT,
    final_price TEXT,

    photo_name TEXT,

    status TEXT DEFAULT 'Pending'
)
""")

# LIVE INVENTORY

cursor.execute("""
CREATE TABLE IF NOT EXISTS inventory (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    source TEXT,

    seller_name TEXT,
    seller_mobile TEXT,

    car_model TEXT,
    reg_year TEXT,
    location TEXT,

    description TEXT,

    selling_price TEXT,

    photo_name TEXT,

    status TEXT DEFAULT 'Published'
)
""")

conn.commit()
conn.close()

print("Database Created Successfully")