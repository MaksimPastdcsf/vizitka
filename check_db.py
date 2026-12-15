import sqlite3

conn = sqlite3.connect("database.db")
rows = conn.execute("SELECT key, value FROM content WHERE key LIKE 'hobby1_img%'").fetchall()
for r in rows:
    print(r)
conn.close()