import sqlite3
from config import DATABASE_PATH
def get_db():
    conn = sqlite3.connect(DATABASE_PATH,check_same_thread=False)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        yield conn,cursor
    finally:
        cursor.close()
        conn.close()
def check_database():
    conn = None

    try:
        conn = sqlite3.connect(DATABASE_PATH)
        conn.execute("SELECT 1").fetchone()
        return True

    except sqlite3.Error:
        return False

    finally:
        if conn is not None:
            conn.close()