import sqlite3
def init_db():
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,description TEXT,priority INTEGER NOT NULL DEFAULT 1,status TEXT NOT NULL DEFAULT 'pending')")
    conn.commit()
    conn.close()

def create_task(title, description=None, priority=1):
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO tasks (title,description,priority) VALUES (?,?,?)",(title,description,priority))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()

def get_task(task_id):
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM tasks WHERE id = ?",(task_id,))
        result = cursor.fetchone()
        return result
    except:
        conn.rollback()
        return None
    finally:
        conn.close()

def get_tasks():
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks")
    result = cursor.fetchall()
    conn.close()
    return result
def update_task_status(task_id, status):
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE tasks SET status = ? WHERE id = ?",(status,task_id))
        conn.commit()
        return cursor.rowcount
    except:
        conn.rollback()
        print("Error updating task status")
        return 0
    finally:
        conn.close()
def delete_task(task_id):
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM tasks WHERE id = ?",(task_id,))
        conn.commit()
        return cursor.rowcount
    except:
        conn.rollback()
        print("Error deleting task")
        return 0
    finally:
        conn.close()
def test_transaction():
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO tasks (title,priority) VALUES (?,?)",('Transaction A',1))
        conn.commit()
        cursor.execute("INSERT INTO tasks (title,priority) VALUES (?,?)",('Transaction B',2))
        cursor.execute("UPDATE tasks SET status = ? WHERE title = ?",('completed','Transaction A'))
        conn.rollback()
        conn.close()
    except:
        conn.rollback()
        conn.close()
    try:
        conn = sqlite3.connect('tasks.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE title = ?",('Transaction A',))
        result = cursor.fetchone()
        print(result)
        cursor.execute("SELECT * FROM tasks WHERE title = ?",('Transaction B',))
        result=cursor.fetchone()
        print(result)
    except:
        conn.rollback()
    finally:
        conn.close()
def main():
    init_db()
    print(create_task("test"))
    print(get_task(2300))
    print(update_task_status(1, "completed"))
    print(delete_task(2300))
    print(create_task("Today's task"))
if __name__ == "__main__":
    main()
