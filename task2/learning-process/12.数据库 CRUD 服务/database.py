import sqlite3
def init_db():
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    try:
        cursor.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,description TEXT,priority INTEGER NOT NULL DEFAULT 1,status TEXT NOT NULL DEFAULT 'pending')")
        conn.commit()
    except:
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def get_db():
    conn = sqlite3.connect('tasks.db',check_same_thread=False)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        yield conn,cursor
    finally:
        cursor.close()
        conn.close()