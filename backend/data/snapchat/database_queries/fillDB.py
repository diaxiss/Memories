import sqlite3
import os
from datetime import datetime as dt

con = sqlite3.connect("../database.db")
cur = con.cursor()

types = {"m4a": "audio", "mp4": "video", "png": "image", "jpg": "image"}

for file in os.listdir("./files"):
    time_created = os.path.getctime(f"./files/{file}")
    time_modified = os.path.getmtime(f"./files/{file}")

    cur.execute('''
        INSERT INTO messages
        VALUES (
            ?, ?, ?
        )
    ''', [file, types[file.split('.')[-1]], dt.fromtimestamp(time_modified).isoformat()])
con.commit()
con.close()