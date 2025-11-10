import sqlite3
import os

DB_NAME = "equipment.db"
IMAGE_FOLDER = "equipment_images"

# Ensure image folder exists
if not os.path.exists(IMAGE_FOLDER):
    os.makedirs(IMAGE_FOLDER)

# Connect/Create database
con = sqlite3.connect(DB_NAME)
cur = con.cursor()

# Drop old table (optional, only for fresh start)
cur.execute("DROP TABLE IF EXISTS equipments")

# Create equipments table with quantity and url
cur.execute("""
CREATE TABLE equipments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    quantity INTEGER DEFAULT 1,
    image_path TEXT,
    url TEXT
)
""")

# Commit and close
con.commit()
con.close()

print("Fresh equipment.db created with 'quantity' and 'url' columns.")
