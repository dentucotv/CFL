import sqlite3

conn = sqlite3.connect("liga.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS amistosos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    solicitante_id INTEGER,
    time TEXT,
    status TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS scrims (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    servidor TEXT,
    host TEXT,
    link TEXT
)
""")

conn.commit()
