import sqlite3


con = sqlite3.connect("../database.db")
cur = con.cursor()

cur.execute('''
    DROP TABLE IF EXISTS messages
''')

cur.execute('''
    CREATE TABLE messages(
        filename TEXT,
        type TEXT,
        timestamp DATETIME
    )
''')

con.commit()
con.close()

