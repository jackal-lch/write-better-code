import sqlite3
from contextlib import closing

def claim(path, key, now, ttl):
    with closing(sqlite3.connect(path)) as db, db:
        cursor = db.execute
        cursor("CREATE TABLE IF NOT EXISTS holds (key TEXT PRIMARY KEY, until INTEGER)")
        row = cursor("SELECT until FROM holds WHERE key=?", (key,)).fetchone()
        if row and row[0] > now:
            return False
        cursor("INSERT OR REPLACE INTO holds VALUES (?, ?)", (key, now + ttl))
        return True
